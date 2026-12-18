// Bộ dựng: đọc kịch bản + thời gian giọng đọc + phong cách → vẽ khung hình ở giây t.
// Trang tuân theo "hợp đồng": window.READY, window.DUR, window.render(t), window.EV (sự kiện âm thanh).
import { em, clamp, doan, lerp, rgba, nhieu, rng } from './lib.js';
import { But, H } from './but.js';
import { veLinhVat } from './linh-vat.js';
import { veBieuTuong } from './bieu-tuong.js';
import { vuaKhung, veChu, vePhuDe, font } from './chu.js';

export const W = 1080, HH = 1920;
const CHUYEN = 0.42; // giây chuyển cảnh

// ---------- thời gian ----------
export function lapLich(kb, tm) {
  const canh = kb.canh;
  let cau;
  if (tm && tm.cau && tm.cau.length === canh.length) cau = tm.cau;
  else {
    // chưa có giọng đọc: ước lượng ~15 ký tự/giây
    let t = 0.5;
    cau = canh.map((c) => {
      const d = Math.max(1.6, (c.loi || c.chu || '').length / 15);
      const r = { t0: t, t1: t + d };
      t += d + 0.35;
      return r;
    });
  }
  const bd = canh.map((c, i) => (i === 0 ? 0 : Math.max(0, cau[i].t0 - 0.3)));
  const tong = (tm && tm.tong) ? Math.max(tm.tong, cau.at(-1).t1 + 1.4) : cau.at(-1).t1 + 1.6;
  const ds = canh.map((c, i) => ({ ...c, i, t0: bd[i], t1: i < canh.length - 1 ? bd[i + 1] : tong, noi0: cau[i].t0, noi1: cau[i].t1 }));
  return { ds, tong };
}

// ---------- miệng theo âm lượng giọng ----------
function doMoMieng(t, lich, bienDo) {
  if (bienDo && bienDo.length) {
    const i = Math.floor(t * 30);
    const v = ((bienDo[i] || 0) + (bienDo[i + 1] || 0)) / 2;
    return clamp(v * 1.5);
  }
  const c = lich.ds.find((c) => t >= c.noi0 && t <= c.noi1);
  if (!c) return 0;
  return clamp(0.2 + Math.abs(Math.sin(t * 13)) * 0.55 * (0.7 + 0.3 * nhieu(t * 4, 9)));
}

// ---------- tiện ích vẽ ----------
function bongBong(b, x, y, w, h, duoi, id) {
  // khung lời thoại có đuôi chỉ về điểm `duoi`
  const r = 48;
  const pts = H.chuNhat(x, y, w, h, r, 8);
  // chèn đuôi vào cạnh dưới
  const cx = clamp(duoi[0], x + r + 40, x + w - r - 40);
  const day = y + h;
  const out = [];
  let chen = false;
  for (let i = 0; i < pts.length; i++) {
    out.push(pts[i]);
    const a = pts[i], c = pts[(i + 1) % pts.length];
    if (!chen && Math.abs(a[1] - day) < 1 && Math.abs(c[1] - day) < 1 && a[0] > cx && c[0] < cx) {
      out.push([cx + 40, day], [duoi[0], duoi[1]], [cx - 40, day]);
      chen = true;
    }
  }
  b.hinh(out, { to: 'the', id });
}

function the(b, x, y, w, h, vai = 'the', id = 'the') {
  b.hinh(H.chuNhat(x, y, w, h, 34, 7), { to: vai, id });
}

function tia(ctx, k, cx, cy, t, mau, n = 14, r0 = 120, r1 = 900) {
  ctx.save();
  ctx.translate(cx, cy);
  ctx.rotate(t * 0.15);
  ctx.fillStyle = rgba(k.mau[mau] || mau, 0.16);
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2, da = Math.PI / n / 1.6;
    ctx.beginPath();
    ctx.moveTo(Math.cos(a - da) * r0, Math.sin(a - da) * r0);
    ctx.lineTo(Math.cos(a - da) * r1, Math.sin(a - da) * r1);
    ctx.lineTo(Math.cos(a + da) * r1, Math.sin(a + da) * r1);
    ctx.lineTo(Math.cos(a + da) * r0, Math.sin(a + da) * r0);
    ctx.fill();
  }
  ctx.restore();
}

function nay(tl, a, dai = 0.45) { return em.nay(doan(tl, a, a + dai)); }

// ---------- các bố cục cảnh ----------
const BO_CUC = {
  'mo-dau'(G) {
    const { b, c, k, canh, tl, d, t } = G;
    tia(b.ctx, k, 540, 1000, t, 'nhan');
    const v = nay(tl, 0.05, 0.5);
    const kt = vuaKhung(c, k, 'tieu-de', canh.chu, 900, 128, 64, 4);
    G.chu.push(() => veChu(c, k, { x: 540, y: Math.max(290 + kt.co * 0.5, 470 - ((kt.dong.length - 1) * kt.co * 0.59)), co: kt.co, dong: kt.dong, hienTu: doan(tl, 0.1, 0.1 + Math.min(1.4, d * 0.45)), nhanTu: canh.nhan_tu || [], mauNhan: 'nhan' }));
    if (canh.bieu_tuong) veBieuTuong(b, canh.bieu_tuong, 830, 900 + Math.sin(t * 2.2) * 14, 125 * nay(tl, 0.5), t, { quay: Math.sin(t * 1.5) * 0.12 });
    veLinhVat(b, 440, 1380, 1.12, { tuThe: tl < 0.9 ? 'ngac' : canh.tu_the || 'vay', tl, t, mieng: G.mieng, vao: doan(tl, 0, 0.5) });
    if (canh.phu) G.chu.push(() => { const p = vuaKhung(c, k, 'than', canh.phu, 860, 52, 36, 2); veChu(c, k, { x: 540, y: 700, co: p.co, dong: p.dong, vai: 'than', mau: 'phu', hienTu: doan(tl, 0.8, 1.2) }); });
  },

  noi(G) {
    const { b, c, k, canh, tl, d, t } = G;
    const kt = vuaKhung(c, k, 'tieu-de', canh.chu, 780, 92, 50, 5);
    const h = kt.dong.length * kt.co * 1.18 + 110;
    const v = nay(tl, 0.12, 0.45);
    b.ctx.save();
    b.ctx.translate(540, 300 + h / 2); b.ctx.scale(v, v); b.ctx.translate(-540, -(300 + h / 2));
    bongBong(b, 90, 300, 900, h, [330, 300 + h + 150], 'bong-bong');
    b.ctx.restore();
    G.chu.push(() => veChu(c, k, { x: 540, y: 300 + 55 + kt.co * 0.6, co: kt.co, dong: kt.dong, hienTu: doan(tl, 0.2, 0.2 + Math.min(1.2, d * 0.4)), nhanTu: canh.nhan_tu || [], mau: 'chuThe' in k.mau ? 'chuThe' : 'chu' }));
    if (canh.bieu_tuong) veBieuTuong(b, canh.bieu_tuong, 790, 1080 + Math.sin(t * 2) * 16, 135 * nay(tl, 0.45), t);
    veLinhVat(b, 330, 1390, 0.98, { tuThe: canh.tu_the || 'gioi-thieu', tl, t, mieng: G.mieng, vao: doan(tl, 0, 0.4) });
  },

  'danh-sach'(G) {
    const { b, c, k, canh, tl, d, t } = G;
    const kt = vuaKhung(c, k, 'tieu-de', canh.chu, 900, 88, 52, 2);
    G.chu.push(() => veChu(c, k, { x: 540, y: 300, co: kt.co, dong: kt.dong, hienTu: doan(tl, 0, 0.5) }));
    const ds = canh.y || [];
    const y0 = 300 + kt.dong.length * kt.co * 1.18 + 40;
    const cao = Math.min(200, (1250 - y0) / Math.max(1, ds.length));
    ds.forEach((it, i) => {
      const t0 = G.mocY[i];
      const v = em.ra(doan(tl, t0, t0 + 0.4));
      if (v <= 0) return;
      const x = lerp(1100, 80, v), y = y0 + i * cao;
      const dangNoi = tl >= t0 && (i === ds.length - 1 || tl < G.mocY[i + 1]);
      b.ctx.save();
      if (dangNoi) { b.ctx.translate(x + 460, y + cao / 2); b.ctx.scale(1.03, 1.03); b.ctx.translate(-(x + 460), -(y + cao / 2)); }
      the(b, x, y, 920, cao - 26, dangNoi ? 'the' : 'the', 'it' + i);
      veBieuTuong(b, it.bieu_tuong || 'dung', x + 85, y + (cao - 26) / 2, Math.min(58, cao * 0.32), t);
      b.ctx.restore();
      G.chu.push(() => {
        const p = vuaKhung(c, k, 'than', it.chu || it, 740, 54, 34, 2);
        veChu(c, k, { x: x + 170, y: y + (cao - 26) / 2 - ((p.dong.length - 1) * p.co * 0.59), co: p.co, dong: p.dong, vai: 'than', canh: 'left', mau: 'chuThe' in k.mau ? 'chuThe' : 'chu' });
      });
    });
    veLinhVat(b, 170, 1450, 0.5, { tuThe: 'chi', tl, t, mieng: G.mieng, vao: doan(tl, 0, 0.4) });
  },

  'so-sanh'(G) {
    const { b, c, k, canh, tl, d, t } = G;
    const kt = vuaKhung(c, k, 'tieu-de', canh.chu, 900, 84, 50, 2);
    G.chu.push(() => veChu(c, k, { x: 540, y: 290, co: kt.co, dong: kt.dong, hienTu: doan(tl, 0, 0.5) }));
    const ben = [
      { o: canh.trai || {}, x: 70, mo: G.mocY[0] ?? 0.3, mac: 'sai', vai: 'xau' },
      { o: canh.phai || {}, x: 555, mo: G.mocY[1] ?? d * 0.45, mac: 'dung', vai: 'tot' },
    ];
    const y = 260 + kt.dong.length * kt.co * 1.18 + 40;
    ben.forEach((s, i) => {
      const v = nay(tl, s.mo, 0.45);
      if (v <= 0) return;
      b.ctx.save();
      b.ctx.translate(s.x + 227, y + 320); b.ctx.scale(v, v); b.ctx.translate(-(s.x + 227), -(y + 320));
      the(b, s.x, y, 455, 640, 'the', 'ss' + i);
      b.hinh(H.chuNhat(s.x + 90, y - 34, 275, 80, 40), { to: s.vai, id: 'nhan-ss' + i, kieuTo: k.but.toNut });
      veBieuTuong(b, s.o.bieu_tuong || s.mac, s.x + 227, y + 210, 95, t);
      b.ctx.restore();
      if (v > 0.6) G.chu.push(() => {
        c.save(); c.font = font(k, 'tieu-de', 46); c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = k.mau.chuNhan || '#FFFFFF'; c.fillText(s.o.nhan || (i ? 'Nên' : 'Đừng'), s.x + 227, y + 6); c.restore();
        const p = vuaKhung(c, k, 'than', s.o.chu || '', 380, 52, 32, 5);
        veChu(c, k, { x: s.x + 227, y: y + 380, co: p.co, dong: p.dong, vai: 'than', mau: 'chuThe' in k.mau ? 'chuThe' : 'chu' });
      });
    });
    const xong = tl > (ben[1].mo + 0.5);
    veLinhVat(b, 540, 1440, 0.5, { tuThe: xong ? 'ok' : 'nghi', tl, t, mieng: G.mieng, vao: doan(tl, 0, 0.4) });
  },

  'con-so'(G) {
    const { b, c, k, canh, tl, d, t } = G;
    tia(b.ctx, k, 540, 640, t, 'vang', 18, 200, 700);
    if (canh.bieu_tuong) veBieuTuong(b, canh.bieu_tuong, 860, 400 + Math.sin(t * 2) * 12, 90 * nay(tl, 0.3), t);
    const so = Number(canh.so || 0);
    const p = em.ra(doan(tl, 0.15, 0.15 + Math.min(1.5, d * 0.5)));
    const hien = canh.so_chu || Math.round(so * p).toLocaleString('vi-VN');
    G.chu.push(() => {
      veChu(c, k, { x: 540, y: 620, co: 250, dong: [(canh.truoc || '') + (p >= 1 && canh.so_chu ? canh.so_chu : hien)], mau: 'nhan', nay: 1 });
      if (canh.don_vi) veChu(c, k, { x: 540, y: 800, co: 80, dong: [canh.don_vi], vai: 'tieu-de' });
      const q = vuaKhung(c, k, 'than', canh.chu || '', 880, 64, 40, 3);
      veChu(c, k, { x: 540, y: 960, co: q.co, dong: q.dong, vai: 'than', hienTu: doan(tl, 0.6, 1.2) });
    });
    veLinhVat(b, 540, 1440, 0.62, { tuThe: canh.tu_the || 'vui', tl, t, mieng: G.mieng, vao: doan(tl, 0, 0.4) });
  },

  meo(G) {
    const { b, c, k, canh, tl, d, t } = G;
    const v = nay(tl, 0.05, 0.5);
    b.ctx.save();
    b.ctx.translate(540, 760); b.ctx.scale(v, v); b.ctx.rotate((1 - v) * 0.1); b.ctx.translate(-540, -760);
    the(b, 90, 420, 900, 700, 'the', 'the-meo');
    b.hinh(H.chuNhat(330, 330, 420, 110, 55), { to: 'nhan', id: 'huy-hieu', kieuTo: k.but.toNut });
    veBieuTuong(b, canh.bieu_tuong || 'bong-den', 540, 630, 130, t);
    b.ctx.restore();
    if (v > 0.7) G.chu.push(() => {
      c.save(); c.font = font(k, 'tieu-de', 64); c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = k.mau.chuNhan || '#FFFFFF';
      c.fillText(canh.nhan || ('MẸO ' + (canh.so ?? '')).trim(), 540, 388); c.restore();
      const q = vuaKhung(c, k, 'tieu-de', canh.chu, 800, 76, 44, 4);
      veChu(c, k, { x: 540, y: 850, co: q.co, dong: q.dong, hienTu: doan(tl, 0.35, 0.35 + Math.min(1.2, d * 0.4)), nhanTu: canh.nhan_tu || [], mau: 'chuThe' in k.mau ? 'chuThe' : 'chu' });
    });
    veLinhVat(b, 190, 1450, 0.52, { tuThe: 'chi-len', tl, t, mieng: G.mieng, vao: doan(tl, 0, 0.4) });
  },

  ket(G) {
    const { b, c, k, canh, tl, d, t, kb } = G;
    for (let i = 0; i < 7; i++) {
      const p = (tl * 0.35 + i / 7) % 1;
      b.ctx.save(); b.ctx.globalAlpha *= Math.sin(p * Math.PI);
      veBieuTuong(b, 'tim', 120 + ((i * 137) % 840), 1300 - p * 1000, 34 + (i % 3) * 10, t);
      b.ctx.restore();
    }
    const kt = vuaKhung(c, k, 'tieu-de', canh.chu || 'Theo dõi kênh nha', 900, 110, 60, 3);
    G.chu.push(() => veChu(c, k, { x: 540, y: 380, co: kt.co, dong: kt.dong, hienTu: doan(tl, 0.05, 0.7) }));
    const v = nay(tl, 0.4) * (1 + Math.sin(t * 6) * 0.04);
    const yN = 380 + kt.dong.length * kt.co * 1.18 + 90;
    b.ctx.save(); b.ctx.translate(540, yN); b.ctx.scale(v, v);
    b.hinh(H.chuNhat(-260, -70, 520, 140, 70), { to: 'nhan', id: 'nut-theo-doi', kieuTo: k.but.toNut });
    b.ctx.restore();
    G.chu.push(() => {
      if (v <= 0.2) return;
      c.save(); c.translate(540, yN); c.scale(v, v);
      c.font = font(k, 'tieu-de', 64); c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = k.mau.chuNhan || '#FFFFFF';
      c.fillText(canh.nut || '+ Theo dõi', 0, 4); c.restore();
      veChu(c, k, { x: 540, y: yN + 150, co: 50, dong: [kb.tai_khoan || '@tenkenh'], vai: 'than', mau: 'phu', hienTu: doan(tl, 0.7, 1) });
    });
    veLinhVat(b, 540, 1420, 0.95, { tuThe: canh.tu_the || 'vay', tl, t, mieng: G.mieng, vao: doan(tl, 0, 0.45) });
  },
  // Ảnh bìa: tiêu đề to + linh vật + biểu tượng, nằm gọn trong vùng lưới hồ sơ TikTok (3:4 ở giữa)
  bia(G) {
    const { b, c, k, canh, t } = G;
    tia(b.ctx, k, 540, 1350, t, 'nhan', 16, 150, 1100);
    const kt = vuaKhung(c, k, 'tieu-de', canh.chu, 960, 160, 72, 3);
    const y0 = 400 + kt.co * 0.5;
    // mặc định tô màu cụm có con số ("3 chỗ", "12.12")
    if (!canh.nhan_tu) { const tu = canh.chu.split(/\s+/); canh.nhan_tu = []; tu.forEach((w, i) => { if (/\d/.test(w)) canh.nhan_tu.push(i, i + 1); }); }
    G.chu.push(() => {
      veChu(c, k, { x: 540, y: y0, co: kt.co, dong: kt.dong, nhanTu: canh.nhan_tu || [], hienTu: canh.nhan_tu ? 1 - 1e-9 : 1, mauNhan: 'nhan' });
      if (canh.phu) { const p = vuaKhung(c, k, 'than', canh.phu, 860, 60, 40, 2); veChu(c, k, { x: 540, y: y0 + kt.dong.length * kt.co * 1.18 + 20, co: p.co, dong: p.dong, vai: 'than', mau: 'phu' }); }
    });
    if (canh.nhan) {
      b.ctx.save(); b.ctx.translate(540, 300); b.ctx.rotate(-0.04);
      b.hinh(H.chuNhat(-200, -50, 400, 100, 50), { to: 'nhan', id: 'nhan-bia', kieuTo: k.but.toNut });
      b.ctx.restore();
      G.chu.push(() => { c.save(); c.translate(540, 300); c.rotate(-0.04); c.font = font(k, 'tieu-de', 56); c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = k.mau.chuNhan || '#FFFFFF'; c.fillText(canh.nhan, 0, 4); c.restore(); });
    }
    if (canh.bieu_tuong) veBieuTuong(b, canh.bieu_tuong, 820, 1300, 140, t, { quay: 0.12 });
    veLinhVat(b, 400, 1720, 1.0, { tuThe: canh.tu_the || 'ngac', tl: 0.3, t, mieng: 0.5, vao: 1 });
  },
};
BO_CUC.cta = BO_CUC.ket;
BO_CUC.hook = BO_CUC['mo-dau'];
export const DS_BO_CUC = Object.keys(BO_CUC);

// mốc xuất hiện của các mục (theo vị trí chữ khoá trong lời đọc)
function mocMuc(canh) {
  const ds = canh.loai === 'so-sanh' ? [canh.trai || {}, canh.phai || {}] : canh.y || [];
  if (!ds.length) return [];
  const d = canh.noi1 - canh.noi0, lech = canh.noi0 - canh.t0;
  const loi = (canh.loi || '').toLowerCase();
  return ds.map((it, i) => {
    const khoa = (it.khi || '').toLowerCase();
    const vt = khoa ? loi.indexOf(khoa) : -1;
    const f = vt >= 0 ? vt / Math.max(1, loi.length) : (canh.loai === 'so-sanh' ? [0.05, 0.5][i] : (i + 0.3) / (ds.length + 0.3));
    return lech + f * d;
  });
}

// ---------- chuyển cảnh ----------
function chuyenCanh(ctx, kieu, A, B, p, i) {
  const loai = kieu.chuyen || 'truot';
  const e = em.vaoRa(p);
  ctx.save();
  if (loai === 'truot') {
    ctx.drawImage(A, -W * e, 0); ctx.drawImage(B, W * (1 - e), 0);
  } else if (loai === 'mo') {
    ctx.globalAlpha = 1 - e; ctx.drawImage(A, 0, 0); ctx.globalAlpha = e; ctx.drawImage(B, 0, 0);
  } else if (loai === 'tron') {
    if (e < 0.5) { ctx.drawImage(A, 0, 0); ctx.globalCompositeOperation = 'destination-in'; ctx.beginPath(); ctx.arc(540, 900, 1250 * (1 - e * 2), 0, 7); ctx.fill(); }
    else { ctx.beginPath(); ctx.arc(540, 900, 1250 * (e - 0.5) * 2, 0, 7); ctx.clip(); ctx.drawImage(B, 0, 0); }
  } else if (loai === 'xoe' || loai === 'xoa') {
    const y = HH * e;
    ctx.save(); ctx.beginPath(); ctx.rect(0, y, W, HH); ctx.clip(); ctx.drawImage(A, 0, 0); ctx.restore();
    ctx.save(); ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(W, 0);
    for (let x = W; x >= 0; x -= 40) ctx.lineTo(x, y + Math.sin(x * 0.03 + i) * 30);
    ctx.closePath(); ctx.clip(); ctx.drawImage(B, 0, 0); ctx.restore();
  } else if (loai === 'pixel') {
    const C = e < 0.5 ? A : B, q = e < 0.5 ? e * 2 : (1 - e) * 2;
    const s = Math.max(1, Math.round(1 + q * 40));
    const tmp = chuyenCanh.tmp || (chuyenCanh.tmp = Object.assign(document.createElement('canvas'), { width: W, height: HH }));
    const tc = tmp.getContext('2d');
    tc.clearRect(0, 0, W, HH); tc.imageSmoothingEnabled = false;
    tc.drawImage(C, 0, 0, W / s, HH / s);
    ctx.imageSmoothingEnabled = false;
    ctx.drawImage(tmp, 0, 0, W / s, HH / s, 0, 0, W, HH);
  } else if (loai === 'lat') {
    const C = e < 0.5 ? A : B, q = e < 0.5 ? 1 - e * 2 : (e - 0.5) * 2;
    ctx.translate(W / 2, 0); ctx.scale(Math.max(0.001, q), 1); ctx.translate(-W / 2, 0);
    ctx.drawImage(C, 0, 0);
  } else { // chop: cắt thẳng + loé sáng
    ctx.drawImage(B, 0, 0);
    ctx.fillStyle = `rgba(255,255,255,${(1 - p) * 0.7})`; ctx.fillRect(0, 0, W, HH);
  }
  ctx.restore();
}

// ---------- khởi tạo trang ----------
export async function khoiDong({ kb, tm, kieu, bienDo, canvas }) {
  canvas.width = W; canvas.height = HH;
  const ctx = canvas.getContext('2d');
  const lich = lapLich(kb, tm);
  const mk = () => Object.assign(document.createElement('canvas'), { width: W, height: HH });
  const lopA = mk(), lopB = mk(), lopHinh = mk(), lopChu = mk(), lopNho = Object.assign(document.createElement('canvas'), { width: W / (kieu.pixel || 1), height: HH / (kieu.pixel || 1) });
  if (kieu.chuanBi) await kieu.chuanBi({ W, H: HH, rng });

  // sự kiện âm thanh
  const EV = [];
  lich.ds.forEach((c, i) => {
    if (i > 0) EV.push({ t: c.t0, loai: 'chuyen' });
    mocMuc(c).forEach((m) => EV.push({ t: c.t0 + m, loai: 'pop' }));
    if (c.loai === 'con-so') EV.push({ t: c.t0 + 0.15, loai: 'dem', dai: 1.2 });
    if (c.loai === 'ket' || c.loai === 'cta') EV.push({ t: c.t0 + 0.4, loai: 'ding' });
    if (c.loai === 'meo' || c.loai === 'mo-dau' || c.loai === 'hook') EV.push({ t: c.t0 + 0.08, loai: 'pop' });
  });

  function veCanh(dich, c, t) {
    const tl = t - c.t0, d = c.t1 - c.t0;
    const h = lopHinh.getContext('2d'), cc = lopChu.getContext('2d');
    h.clearRect(0, 0, W, HH); cc.clearRect(0, 0, W, HH);
    const b = new But(h, kieu, t);
    const G = { b, c: cc, k: kieu, canh: c, tl, d, t, kb, chu: [], mieng: doMoMieng(t, lich, bienDo), mocY: mocMuc(c) };
    (BO_CUC[c.loai] || BO_CUC.noi)(G);
    G.chu.forEach((f) => f());
    const dc = dich.getContext('2d');
    dc.clearRect(0, 0, W, HH);
    if (kieu.pixel) {
      const n = lopNho.getContext('2d');
      n.clearRect(0, 0, lopNho.width, lopNho.height);
      n.imageSmoothingEnabled = true;
      n.drawImage(lopHinh, 0, 0, lopNho.width, lopNho.height);
      dc.imageSmoothingEnabled = false;
      dc.drawImage(lopNho, 0, 0, W, HH);
    } else dc.drawImage(lopHinh, 0, 0);
    if (kieu.hauKyHinh) kieu.hauKyHinh(dc, W, HH, t);
    dc.drawImage(lopChu, 0, 0);
  }

  function render(t) {
    t = clamp(t, 0, lich.tong);
    const ds = lich.ds;
    let i = ds.findIndex((c) => t >= c.t0 && t < c.t1);
    if (i < 0) i = ds.length - 1;
    const c = ds[i];
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.clearRect(0, 0, W, HH);
    kieu.nen(ctx, W, HH, t, c, i);
    const p = (t - c.t0) / CHUYEN;
    if (i > 0 && p < 1) {
      veCanh(lopA, ds[i - 1], t);
      veCanh(lopB, c, t);
      chuyenCanh(ctx, kieu, lopA, lopB, p, i);
    } else {
      veCanh(lopB, c, t);
      ctx.drawImage(lopB, 0, 0);
    }
    // nhãn kênh
    if (kb.nhan_kenh !== false) {
      ctx.save();
      ctx.font = font(kieu, 'tieu-de', 34);
      const s = kb.ten_kenh || 'Tên kênh';
      const w = ctx.measureText(s).width + 70;
      ctx.globalAlpha = 0.92;
      ctx.fillStyle = kieu.mau.nhan; ctx.beginPath(); ctx.roundRect(540 - w / 2, 150, w, 60, 30); ctx.fill();
      ctx.fillStyle = kieu.mau.chuNhan || '#FFFFFF'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText(s, 540, 182);
      ctx.restore();
    }
    // phụ đề
    if (kb.phu_de !== false) {
      const n = ds.find((x) => t >= x.noi0 - 0.05 && t <= x.noi1 + 0.25);
      if (n && n.loi) vePhuDe(ctx, kieu, n.phu_de || n.loi, clamp((t - n.noi0) / (n.noi1 - n.noi0)), W, 1560);
    }
    if (kieu.lopPhu) kieu.lopPhu(ctx, W, HH, t);
  }

  // ảnh bìa (dùng làm khung đầu tiên của video để TikTok lấy làm bìa mặc định)
  function renderBia() {
    const c0 = lich.ds[0], bia = kb.bia || {};
    const tB = 0.7;
    const canh = { loai: 'bia', t0: tB - 10, t1: tB + 10, noi0: 99, noi1: 99, chu: bia.chu || kb.tieu_de || c0.chu, phu: bia.phu, nhan: bia.nhan ?? 'MẸO HAY',
      nhan_tu: bia.nhan_tu, bieu_tuong: bia.bieu_tuong || c0.bieu_tuong, tu_the: bia.tu_the };
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.clearRect(0, 0, W, HH);
    kieu.nen(ctx, W, HH, tB, c0, 0);
    veCanh(lopB, canh, tB);
    ctx.drawImage(lopB, 0, 0);
    if (kieu.lopPhu) kieu.lopPhu(ctx, W, HH, tB);
  }

  return { render, renderBia, tong: lich.tong, EV, lich };
}
