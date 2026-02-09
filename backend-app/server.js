import 'dotenv/config'; // Loads .env automatically
import express from 'express';
import axios from 'axios';
import cors from 'cors';
import fs from 'fs';
import path from 'path';
import multer from 'multer';
import FormData from 'form-data';
import { fileURLToPath } from 'url';

// Fix __dirname for ES Modules
const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

console.log("DEBUG: Starting server.js (ESM)...");

const upload = multer({ storage: multer.memoryStorage() });

const app = express();
const PORT = process.env.PORT || 3000;

app.use(cors());
app.use(express.json());

// Ensure uploads dir exists
const uploadDir = path.join(__dirname, 'uploads');
if (!fs.existsSync(uploadDir)) {
    fs.mkdirSync(uploadDir);
}
// Serve static files from uploads directory
app.use('/uploads', express.static(uploadDir));

// Ensure banner uploads dir exists
const bannerUploadDir = path.join(uploadDir, 'banner');
if (!fs.existsSync(bannerUploadDir)) {
    fs.mkdirSync(bannerUploadDir);
}

// Debugging: Catch process crashes
process.on('uncaughtException', (err) => {
    console.error('UNCAUGHT EXCEPTION:', err);
});

process.on('unhandledRejection', (reason, promise) => {
    console.error('UNHANDLED REJECTION:', reason);
});

app.get('/', (req, res) => {
    res.send('Backend Node.js Berjalan!');
});

// Import DB modules (Assuming they are also ESM or compatible)
// Note: If db_app.js uses module.exports, we might need default import.
// Let's assume user didn't change db files, which likely use CommonJS. 
// Node usually handles CJS import in ESM smoothly via default import.
import db from './db_app.js';
import db_banner from './db_banner.js';

// --- APP ENDPOINT ---
app.get('/api/apps', (req, res) => {
    const query = `
        SELECT * FROM aplikasi 
        ORDER BY 
        CASE 
            WHEN Priority = 'High' THEN 1 
            WHEN Priority = 'Medium' THEN 2 
            WHEN Priority = 'Low' THEN 3 
            ELSE 4 
        END ASC
    `;

    db.query(query, (err, results) => {
        if (err) {
            console.error("Error fetching apps:", err);
            return res.status(500).json({ error: "Database error" });
        }
        res.json(results);
    });
});

// --- BANNER ENDPOINTS ---
app.get('/api/banner', (req, res) => {
    const query = "SELECT * FROM banners WHERE is_active = 1 ORDER BY created_at DESC";
    db_banner.query(query, (err, results) => {
        if (err) {
            console.error("Error fetching banners:", err);
            return res.status(500).json({ error: "Database error" });
        }
        res.json(results);
    });
});

app.post('/api/banner', upload.single('image'), (req, res) => {
    const saveToDb = (title, description, dbImagePath) => {
        const insertQuery = "INSERT INTO banners (title, description, image_path, is_active, created_at) VALUES (?, ?, ?, 1, NOW())";
        db_banner.query(insertQuery, [title, description, dbImagePath], (err, result) => {
            if (err) {
                console.error("Error inserting banner DB:", err);
                return res.status(500).json({ error: "Database error" });
            }
            res.json({ success: true, image_path: dbImagePath, id: result.insertId });
        });
    };

    const title = req.body.title || 'Banner';
    const description = req.body.description || '';

    if (req.body.imageUrl) {
        return saveToDb(title, description, req.body.imageUrl);
    }

    if (req.file) {
        const filename = Date.now() + '-' + req.file.originalname;
        const filepath = path.join(bannerUploadDir, filename);

        fs.writeFile(filepath, req.file.buffer, (err) => {
            if (err) {
                console.error("Error saving banner image:", err);
                return res.status(500).json({ error: "Failed to save image" });
            }
            const dbImagePath = `uploads/banner/${filename}`;
            saveToDb(title, description, dbImagePath);
        });
    } else {
        return res.status(400).json({ error: "No image file or URL provided" });
    }
});

app.delete('/api/banner/:id', (req, res) => {
    const id = req.params.id;
    const query = "DELETE FROM banners WHERE id = ?";

    db_banner.query(query, [id], (err, result) => {
        if (err) {
            console.error("Error deleting banner:", err);
            return res.status(500).json({ error: "Database error" });
        }
        res.json({ success: true });
    });
});

// --- RAG AI ENDPOINTS ---

app.post('/api/chat', async (req, res) => {
    try {
        const { message, division } = req.body;
        if (!message) return res.status(400).json({ error: "Pesan tidak boleh kosong" });

        let pythonChatUrl = "http://localhost:8000/api/v1/chat/";
        if (process.env.PYTHON_API_URL) {
            let base = process.env.PYTHON_API_URL.replace(/\/$/, "");
            pythonChatUrl = `${base}/api/v1/chat/`;
        }

        console.log(`[LOG] Forwarding Chat to: ${pythonChatUrl}`);

        const pythonResponse = await axios.post(pythonChatUrl, { query: message });
        let botData = pythonResponse.data;
        let responsePayload = { answer: "", source_documents: [] };

        if (typeof botData === 'object') {
            responsePayload = botData;
        } else {
            responsePayload.answer = JSON.stringify(botData);
        }

        res.json({ success: true, reply: responsePayload });

    } catch (error) {
        console.error("Error connecting to AI:", error.message);
        if (error.code === 'ECONNREFUSED') {
            return res.status(503).json({ error: "Server AI (Python) is unreachable." });
        }
        res.status(500).json({ error: "Server Error." });
    }
});

app.get('/api/documents', async (req, res) => {
    try {
        let pythonBaseUrl = "http://localhost:8000";
        if (process.env.PYTHON_API_URL) {
            const tempUrl = new URL(process.env.PYTHON_API_URL);
            pythonBaseUrl = `${tempUrl.protocol}//${tempUrl.host}`;
        }
        const pythonDocsUrl = `${pythonBaseUrl}/api/v1/admin/list_docs`;
        console.log(`[LOG] Fetching docs: ${pythonDocsUrl}`);

        const response = await axios.get(pythonDocsUrl);
        res.json(response.data);
    } catch (error) {
        console.error("Error fetching docs:", error.message);
        res.status(500).json({ error: "Failed to fetch documents" });
    }
});

app.post('/api/documents', upload.single('file'), async (req, res) => {
    try {
        if (!req.file) return res.status(400).json({ error: "No file" });

        const { division, classification, type } = req.body;
        const form = new FormData();
        form.append('file', req.file.buffer, req.file.originalname);
        form.append('doc_type', type || 'General');
        form.append('division', division || 'General');
        form.append('classification', classification || 'Public');

        let pythonBaseUrl = "http://localhost:8000";
        if (process.env.PYTHON_API_URL) {
            const tempUrl = new URL(process.env.PYTHON_API_URL);
            pythonBaseUrl = `${tempUrl.protocol}//${tempUrl.host}`;
        }
        const pythonUploadUrl = `${pythonBaseUrl}/api/v1/admin/upload`;

        const response = await axios.post(pythonUploadUrl, form, { headers: { ...form.getHeaders() } });
        res.json({ success: true, data: response.data });
    } catch (error) {
        console.error("Upload error:", error.message);
        res.status(500).json({ error: "Upload failed" });
    }
});

app.delete('/api/documents/:id', async (req, res) => {
    try {
        const docId = req.params.id;
        let pythonBaseUrl = "http://localhost:8000";
        if (process.env.PYTHON_API_URL) {
            const tempUrl = new URL(process.env.PYTHON_API_URL);
            pythonBaseUrl = `${tempUrl.protocol}//${tempUrl.host}`;
        }
        const pythonDeleteUrl = `${pythonBaseUrl}/api/v1/admin/delete/${docId}`;
        const response = await axios.delete(pythonDeleteUrl);
        res.json(response.data);
    } catch (error) {
        console.error("Delete error:", error.message);
        res.status(500).json({ error: "Delete failed" });
    }
});

app.post('/api/documents/toggle', async (req, res) => {
    try {
        const { id, is_active } = req.body;
        let pythonBaseUrl = "http://localhost:8000";
        if (process.env.PYTHON_API_URL) {
            const tempUrl = new URL(process.env.PYTHON_API_URL);
            pythonBaseUrl = `${tempUrl.protocol}//${tempUrl.host}`;
        }
        const pythonToggleUrl = `${pythonBaseUrl}/api/v1/admin/toggle`;
        const response = await axios.post(pythonToggleUrl, { doc_id: id, is_active: is_active });
        res.json(response.data);
    } catch (error) {
        console.error("Toggle error:", error.message);
        res.status(500).json({ error: "Toggle failed" });
    }
});

const server = app.listen(PORT, () => {
    console.log(`Server running at http://localhost:${PORT}`);
});
