// Xuất hình / video từ trang index.html bằng trình duyệt không giao diện (Playwright + ffmpeg).
//
//   node render.mjs anh      du-an/<ten> 0.5 3 7.2        [--phong-cach but-sap] [--khong-giong]
//   node render.mjs video    du-an/<ten>                  [--phong-cach x] [--fps 30] [--luong 4] [--ra file.mp4]
//   node render.mjs bang-mau du-an/<ten> [--canh 1] [--t 1.6]   → ảnh ghép tất cả phong cách
//   node render.mjs bia      du-an/<ten>                  → xuat/bia.jpg (ảnh bìa 1080x1920)
//   node render.mjs su-kien  du-an/<ten>                  → su-kien.json (thời lượng + mốc âm thanh)
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { spawn, spawnSync } from 'node:child_process';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const GOC = path.dirname(fileURLToPath(import.meta.url));
const W = 1080, H = 1920;

const [, , lenh, duAnArg, ...con] = process.argv;
if (!lenh || !duAnArg) { console.log(fs.readFileSync(fileURLToPath(import.meta.url), 'utf8').split('\n').slice(0, 7).join('\n')); process.exit(1); }
const co = (ten, md) => { const i = con.indexOf('--' + ten); return i >= 0 ? (con[i + 1] && !con[i + 1].startsWith('--') ? con[i + 1] : true) : md; };
const CO_GIA_TRI = ['--phong-cach', '--fps', '--luong', '--ra', '--canh', '--t', '--cot', '--chi-canh'];
const soT = con.filter((x, i) => !x.startsWith('--') && !CO_GIA_TRI.includes(con[i - 1])).map(Number).filter((x) => !isNaN(x));
const duAn = path.relative(GOC, path.resolve(duAnArg)).split(path.sep).join('/');
const DA = path.join(GOC, duAn);

export function timFfmpeg() {
  const ds = [process.env.FFMPEG, 'ffmpeg'].filter(Boolean);
  for (const f of ds) { try { if (spawnSync(f, ['-version']).status === 0) return f; } catch {} }
  throw new Error('Không tìm thấy ffmpeg (đặt biến FFMPEG=đường dẫn ffmpeg)');
}

// máy chủ tĩnh nhỏ (trình duyệt không cho fetch file:// )
const LOAI = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.css': 'text/css', '.woff2': 'font/woff2', '.png': 'image/png', '.jpg': 'image/jpeg' };
function moMayChu() {
  return new Promise((ok) => {
    const sv = http.createServer((req, res) => {
      const p = path.join(GOC, decodeURIComponent(new URL(req.url, 'http://x').pathname));
      if (!p.startsWith(GOC) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
      res.writeHead(200, { 'content-type': LOAI[path.extname(p)] || 'application/octet-stream', 'cache-control': 'no-store' });
      fs.createReadStream(p).pipe(res);
    });
    sv.listen(0, '127.0.0.1', () => ok(sv));
  });
}

async function moTrang(trinh, cong, pc) {
  const pg = await trinh.newPage({ viewport: { width: 540, height: 960 } });
  const loi = [];
  pg.on('pageerror', (e) => loi.push(e.message));
  pg.on('console', (m) => { if (m.type() === 'error') loi.push(m.text()); });
  const q = new URLSearchParams({ du_an: duAn });
  if (pc) q.set('phong_cach', pc);
  if (co('khong-giong')) q.set('khong_giong', '1');
  if (co('chi-canh')) q.set('canh', co('chi-canh'));
  await pg.goto(`http://127.0.0.1:${cong}/index.html?${q}`);
  await pg.waitForFunction('window.READY === true || false', null, { timeout: 60000 }).catch(() => {});
  if (loi.length) throw new Error('Lỗi trang: ' + loi.join(' | '));
  return pg;
}

const chup = (pg, t, q = 0.92, bia = false) => pg.evaluate(([t, q, bia]) => { if (bia) window.renderBia(); else window.render(t); return document.getElementById('c').toDataURL('image/jpeg', q).split(',')[1]; }, [t, q, bia]).then((b) => Buffer.from(b, 'base64'));

async function main() {
  const sv = await moMayChu();
  const cong = sv.address().port;
  const trinh = await chromium.launch(process.env.CHROMIUM ? { executablePath: process.env.CHROMIUM } : {});
  try {
    const pc = co('phong-cach');
    if (lenh === 'anh') {
      const pg = await moTrang(trinh, cong, pc);
      const ra = path.join(DA, 'xem-truoc'); fs.mkdirSync(ra, { recursive: true });
      const ten = pc || JSON.parse(fs.readFileSync(path.join(DA, 'kich-ban.json'), 'utf8')).phong_cach || 'nha-am';
      for (const t of soT.length ? soT : [1]) {
        const f = path.join(ra, `${ten}_${t.toFixed(2)}.jpg`);
        fs.writeFileSync(f, await chup(pg, t));
        console.log(f);
      }
    } else if (lenh === 'bia') {
      const pg = await moTrang(trinh, cong, pc);
      const ra = path.join(DA, 'xuat'); fs.mkdirSync(ra, { recursive: true });
      const f = path.join(ra, 'bia.jpg');
      fs.writeFileSync(f, await chup(pg, 0, 0.95, true));
      console.log(f);
    } else if (lenh === 'su-kien') {
      const pg = await moTrang(trinh, cong, pc);
      const sk = await pg.evaluate(() => ({ dur: window.DUR, ev: window.EV, canh: window.LICH }));
      fs.writeFileSync(path.join(DA, 'su-kien.json'), JSON.stringify(sk, null, 1));
      console.log('su-kien.json', sk.dur.toFixed(2) + ' giây', sk.ev.length, 'sự kiện');
    } else if (lenh === 'video') {
      const fps = Number(co('fps', 30)), luong = Number(co('luong', Math.min(6, Math.max(1, os.cpus().length - 1))));
      const ff = timFfmpeg();
      const pg0 = await moTrang(trinh, cong, pc);
      const sk = await pg0.evaluate(() => ({ dur: window.DUR, ev: window.EV, canh: window.LICH }));
      fs.writeFileSync(path.join(DA, 'su-kien.json'), JSON.stringify(sk, null, 1));
      await pg0.close();
      const n = Math.ceil(sk.dur * fps);
      const tam = path.join(DA, 'xuat', '.tam'); fs.mkdirSync(tam, { recursive: true });
      const phan = Math.ceil(n / luong);
      let xong = 0; const bd = Date.now();
      await Promise.all(Array.from({ length: luong }, async (_, k) => {
        const a = k * phan, b = Math.min(n, a + phan);
        if (a >= b) return;
        const pg = await moTrang(trinh, cong, pc);
        const p = spawn(ff, ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-pix_fmt', 'yuv420p', path.join(tam, `p${k}.mp4`)], { stdio: ['pipe', 'inherit', 'inherit'] });
        for (let f = a; f < b; f++) {
          const buf = await chup(pg, f / fps, 0.95, f < 2); // 2 khung đầu = ảnh bìa (TikTok lấy làm bìa mặc định)
          if (!p.stdin.write(buf)) await new Promise((r) => p.stdin.once('drain', r));
          if (++xong % 60 === 0) process.stdout.write(`\r${xong}/${n} khung (${((Date.now() - bd) / 1000).toFixed(0)} giây)`);
        }
        p.stdin.end();
        await new Promise((r) => p.on('close', r));
        await pg.close();
      }));
      const ds = Array.from({ length: luong }, (_, k) => path.join(tam, `p${k}.mp4`)).filter(fs.existsSync);
      fs.writeFileSync(path.join(tam, 'ds.txt'), ds.map((f) => `file '${f.split(path.sep).join('/')}'`).join('\n'));
      const ra = co('ra', path.join(DA, 'xuat', 'hinh.mp4'));
      spawnSync(ff, ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', path.join(tam, 'ds.txt'), '-c', 'copy', ra], { stdio: 'inherit' });
      fs.rmSync(tam, { recursive: true, force: true });
      console.log(`\nĐã xuất ${ra}: ${n} khung, ${sk.dur.toFixed(1)} giây, mất ${((Date.now() - bd) / 1000).toFixed(0)} giây`);
    } else if (lenh === 'bang-mau') {
      const ff = timFfmpeg();
      const ds = fs.readdirSync(path.join(GOC, 'phong-cach')).filter((f) => f.endsWith('.js')).map((f) => f.replace('.js', '')).sort();
      const tam = path.join(DA, 'xem-truoc', '.bang'); fs.mkdirSync(tam, { recursive: true });
      const t = Number(co('t', 1.6));
      let i = 0;
      for (const ten of ds) {
        const pg = await moTrang(trinh, cong, ten);
        const lich = await pg.evaluate(() => window.LICH);
        const c = lich[Math.min(lich.length - 1, Number(co('canh', 1)))];
        fs.writeFileSync(path.join(tam, `b${String(i++).padStart(2, '0')}.jpg`), await chup(pg, c.t0 + t));
        await pg.close();
        console.log('  ' + ten);
      }
      const cot = Number(co('cot', 4)), hang = Math.ceil(ds.length / cot);
      const ra = path.join(DA, 'xem-truoc', `bang-phong-cach.jpg`);
      spawnSync(ff, ['-y', '-loglevel', 'error', '-i', path.join(tam, 'b%02d.jpg'), '-vf', `scale=360:640,tile=${cot}x${hang}:padding=8:color=white`, '-frames:v', '1', '-q:v', '3', ra], { stdio: 'inherit' });
      fs.rmSync(tam, { recursive: true, force: true });
      console.log(ra);
    } else throw new Error('Lệnh không rõ: ' + lenh);
  } finally {
    await trinh.close();
    sv.close();
  }
}
main().catch((e) => { console.error(e.message || e); process.exit(1); });
