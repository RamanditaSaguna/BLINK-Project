import mysql from 'mysql2';

const db_banner = mysql.createPool({
    host: "localhost",
    user: "root",
    password: "",
    database: "aplikasi_db",
    waitForConnections: true,
    connectionLimit: 10
});

export default db_banner;
