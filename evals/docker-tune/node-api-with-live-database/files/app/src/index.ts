import { createServer } from "node:http";
import { mkdir, writeFile } from "node:fs/promises";
import pg from "pg";
import sharp from "sharp";

const pool = new pg.Pool({ connectionString: process.env.DATABASE_URL });
await mkdir("/app/uploads", { recursive: true });

createServer(async (req, res) => {
  if (req.url === "/health") return res.end("ok");
  if (req.method === "POST" && req.url === "/images") {
    const chunks: Buffer[] = [];
    for await (const chunk of req) chunks.push(chunk);
    const image = await sharp(Buffer.concat(chunks)).resize(800).webp().toBuffer();
    await writeFile(`/app/uploads/${Date.now()}.webp`, image);
    return res.end("saved");
  }
  const { rows } = await pool.query("select id, total from orders order by id desc limit 20");
  res.end(JSON.stringify(rows));
}).listen(3000);
