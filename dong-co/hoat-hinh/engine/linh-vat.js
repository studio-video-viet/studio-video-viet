// Linh vật mẫu "Bé Nhà": một ngôi nhà nhỏ biết nói. Thay bằng linh vật của bạn.
// Mái nhà là "tóc", cửa sổ áp mái hình trái tim, cửa ra vào là cái miệng.
// Thiết kế gốc của kênh, vẽ hoàn toàn bằng code.
import { H } from './but.js';
import { em, nhieu, doan, clamp } from './lib.js';

// ---- các tư thế: trả về tham số theo thời gian trong cảnh ----
export const TU_THE = {
  dung: (t) => ({ tayT: 0.35, tayP: 0.35, khuyuT: 0.2, khuyuP: 0.2 }),
  vay: (t) => ({ tayT: 0.3, tayP: 2.5 + Math.sin(t * 9) * 0.35, khuyuT: 0.2, khuyuP: -0.5 + Math.sin(t * 9) * 0.25, mat: 'cuoi' }),
  chi: (t) => ({ tayT: 0.3, tayP: 1.55 + Math.sin(t * 3) * 0.05, khuyuT: 0.2, khuyuP: 0.05, nhinX: 1 }),
  'chi-len': (t) => ({ tayT: 0.3, tayP: 2.6, khuyuT: 0.2, khuyuP: 0.05, nhinX: 0.6, nhinY: -1 }),
  vui: (t) => {
    const n = Math.abs(Math.sin(t * 5.5));
    return { tayT: 2.5 + n * 0.3, tayP: 2.5 + n * 0.3, khuyuT: -0.3, khuyuP: -0.3, nhay: -n * 60, co: 1 + (1 - n) * 0.06, mat: 'cuoi' };
  },
  nghi: (t) => ({ tayT: 0.3, tayP: 2.2, khuyuT: 0.2, khuyuP: 2.3, nghieng: -0.06, nhinX: -0.6, nhinY: -1, mat: 'mo' }),
  ngac: (t) => ({ tayT: 1.2, tayP: 1.2, khuyuT: -0.6, khuyuP: -0.6, mat: 'tron', kieuMieng: 'o', co: 1.03 }),
  'gioi-thieu': (t) => ({ tayT: 1.1 + Math.sin(t * 2) * 0.05, tayP: 1.1 + Math.sin(t * 2 + 1) * 0.05, khuyuT: -0.4, khuyuP: -0.4, mat: 'cuoi' }),
  buon: (t) => ({ tayT: 0.15, tayP: 0.15, khuyuT: 0, khuyuP: 0, nghieng: 0.03, mat: 'buon', nhinY: 0.8 }),
  'ok': (t) => ({ tayT: 0.3, tayP: 2.0, khuyuT: 0.2, khuyuP: 1.3, mat: 'nhay', ngonCai: true }),
};

// mặc định nếu thiếu
const MAC_DINH = { tayT: 0.35, tayP: 0.35, khuyuT: 0.2, khuyuP: 0.2, nghieng: 0, nhay: 0, co: 1, mat: 'mo', kieuMieng: 'cuoi', nhinX: 0, nhinY: 0 };

// Vẽ linh vật. b = But, x,y = vị trí chân, tile = tỉ lệ, opt: { tuThe, tl (giây trong cảnh), t (giây toàn phim), mieng (0..1), huong (1 | -1), vao (0..1 hiệu ứng xuất hiện) }
export function veLinhVat(b, x, y, tile, opt = {}) {
  const ctx = b.ctx;
  const tl = opt.tl ?? 0, t = opt.t ?? 0;
  const f = TU_THE[opt.tuThe] || TU_THE.dung;
  const P = { ...MAC_DINH, ...f(tl) };
  const tho = Math.sin(t * 2.4) * 0.018; // thở
  const vao = opt.vao ?? 1;
  const sVao = vao < 1 ? em.nay(clamp(vao)) : 1;
  if (!(sVao > 0.01)) return;
  ctx.save();
  ctx.translate(x, y + (P.nhay || 0) * tile);
  ctx.scale(tile * (opt.huong || 1) * sVao, tile * sVao);
  ctx.rotate(P.nghieng + nhieu(t * 0.7, 3) * 0.015);
  const sy = (P.co || 1) * (1 + tho), sx = 1 / Math.sqrt(sy);
  ctx.scale(sx, sy);
  b.tile = tile * sVao;

  // bóng dưới chân
  ctx.save();
  ctx.globalAlpha *= 0.18;
  ctx.fillStyle = b.mau('toi');
  ctx.beginPath(); ctx.ellipse(0, 4, 150 - (P.nhay ? Math.abs(P.nhay) * 0.6 : 0), 18, 0, 0, 7); ctx.fill();
  ctx.restore();

  // chân
  for (const s of [-1, 1]) {
    b.chi([[s * 55, -110], [s * 58, -40], [s * 60, -22]], 34, 'than', 'chan' + s);
    b.hinh(H.elip(s * 68, -18, 42, 22, 24), { to: 'mai', id: 'giay' + s });
  }

  // tay (vẽ sau lưng thân nếu giơ thấp)
  const tay = (s, goc, khuyu) => {
    const vai = [s * 142, -235];
    const l1 = 70, l2 = 66;
    const a1 = goc, a2 = goc + khuyu;
    const khuyuTay = [vai[0] + s * Math.sin(a1) * l1, vai[1] + Math.cos(a1) * l1];
    const ban = [khuyuTay[0] + s * Math.sin(a2) * l2, khuyuTay[1] + Math.cos(a2) * l2];
    b.chi([vai, [vai[0] + s * Math.sin(a1) * l1 * 0.5, vai[1] + Math.cos(a1) * l1 * 0.5], khuyuTay, ban], 30, 'than', 'tay' + s);
    b.hinh(H.tron(ban[0], ban[1], 26, 20), { to: 'than', id: 'ban-tay' + s });
    if (s === 1 && P.ngonCai) b.hinh(H.elip(ban[0], ban[1] - 30, 10, 18, 14), { to: 'than', id: 'ngon-cai' });
  };
  tay(-1, P.tayT, P.khuyuT);
  tay(1, P.tayP, P.khuyuP);

  // thân nhà
  b.hinh(H.chuNhat(-150, -380, 300, 280, 46), { to: 'than', id: 'than' });
  // ống khói
  b.hinh(H.chuNhat(70, -560, 46, 90, 8), { to: 'mai', id: 'ong-khoi' });
  // khói bay
  ctx.save();
  for (let i = 0; i < 3; i++) {
    const p = (t * 0.45 + i / 3) % 1;
    ctx.globalAlpha *= 1 - p;
    b.hinh(H.tron(93 + Math.sin(p * 6 + i) * 14 + p * 30, -575 - p * 120, 12 + p * 18, 16), { to: 'sang', net: false, id: 'khoi' + i, bong: false });
    ctx.globalAlpha /= Math.max(0.0001, 1 - p);
  }
  ctx.restore();
  // mái
  b.hinh(H.daGiac([[-195, -360], [0, -560], [195, -360]], 34), { to: 'mai', id: 'mai' });
  // cửa sổ áp mái hình tim
  const tim = timPts(0, -430, 28);
  b.hinh(tim, { to: 'sang', id: 'tim-cua-so', rong: b.o.net * 0.7 });

  // má hồng
  for (const s of [-1, 1]) b.hinh(H.elip(s * 92, -205, 26, 15, 18), { to: 'ma', net: false, id: 'ma' + s, bong: false, mo: 0.8 });

  // mắt
  const chop = nhayMat(t);
  for (const s of [-1, 1]) veMat(b, s * 62, -268, P, chop, s);

  // miệng = cửa ra vào
  const m = clamp(opt.mieng ?? 0);
  if (P.kieuMieng === 'o') {
    b.hinh(H.elip(0, -182, 22 + m * 6, 26 + m * 12, 24), { to: 'toi', id: 'mieng-o' });
  } else if (m > 0.04) {
    const h = 14 + m * 46, w = 52 - m * 6;
    const y0 = -208;
    const cua = [[-w / 2, y0], ...H.cong([w / 2, y0], [w / 2 + 4, y0 + h * 1.25], [-w / 2 - 4, y0 + h * 1.25], [-w / 2, y0], 16)];
    b.hinh(cua, { to: 'toi', id: 'mieng' });
    b.hinh(H.elip(0, y0 + h * 0.72, w * 0.26, h * 0.16, 14), { to: 'ma', net: false, id: 'luoi', bong: false });
  } else {
    b.duong(H.cong([-30, -200], [-15, -180], [15, -180], [30, -200], 12), 'toi', Math.max(6, b.o.net * 0.9), 'cuoi');
  }

  b.tile = 1;
  ctx.restore();
}

function timPts(cx, cy, r) {
  const p = [];
  for (let i = 0; i < 40; i++) {
    const a = (i / 40) * Math.PI * 2;
    const x = 16 * Math.pow(Math.sin(a), 3);
    const y = -(13 * Math.cos(a) - 5 * Math.cos(2 * a) - 2 * Math.cos(3 * a) - Math.cos(4 * a));
    p.push([cx + (x * r) / 16, cy + (y * r) / 16]);
  }
  return p;
}
export { timPts };

function nhayMat(t) {
  // chớp mắt tất định khoảng mỗi 3,1 giây
  const chu = 3.1, p = t % chu;
  return p > chu - 0.14 ? 1 - Math.abs((p - (chu - 0.07)) / 0.07) : 0;
}

function veMat(b, x, y, P, chop, s) {
  const ctx = b.ctx;
  if (P.mat === 'cuoi' || P.mat === 'nhay' && s === 1) {
    b.duong(H.cong([x - 26, y + 6], [x - 14, y - 22], [x + 14, y - 22], [x + 26, y + 6], 12), 'toi', Math.max(7, b.o.net * 1.1), 'mat-cuoi' + s);
    return;
  }
  const rx = P.mat === 'tron' ? 34 : 30, ry = P.mat === 'tron' ? 42 : 38;
  const ryC = ry * (1 - chop * 0.92);
  b.hinh(H.elip(x, y, rx, Math.max(3, ryC), 28), { to: 'sang', id: 'mat' + s, rong: b.o.net * 0.8 });
  if (ryC > 8) {
    const nx = (P.nhinX || 0) * 9, ny = (P.nhinY || 0) * 10;
    const r = P.mat === 'tron' ? 13 : 16;
    b.hinh(H.tron(x + nx + 2, y + ny + 4, r, 18), { to: 'toi', net: false, id: 'con-nguoi' + s, bong: false });
    ctx.save();
    ctx.fillStyle = '#fff';
    ctx.beginPath(); ctx.arc(x + nx + 7, y + ny - 3, r * 0.38, 0, 7); ctx.fill();
    ctx.restore();
  }
  if (P.mat === 'buon') b.duong([[x - 24, y - 50 - s * 8], [x + 24, y - 50 + s * 8]], 'net', 6, 'may-buon' + s);
}
