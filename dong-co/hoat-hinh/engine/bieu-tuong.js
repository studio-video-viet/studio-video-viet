// Thư viện biểu tượng vẽ bằng code (khung -100..100). Màu theo vai trò của phong cách.
import { H } from './but.js';
import { timPts } from './linh-vat.js';

const B = {
  'bong-den': (b, t) => {
    b.hinh([...H.cong([-40, 30], [-75, -5], [-70, -85], [0, -88], 14), ...H.cong([0, -88], [70, -85], [75, -5], [40, 30], 14)], { to: 'vang', id: 'den' });
    b.hinh(H.chuNhat(-34, 28, 68, 46, 10), { to: 'phu', id: 'duoi-den' });
    b.duong([[-30, 45], [30, 45]], 'net', 5, 'r1');
    b.duong([[-25, -20], [-10, 0], [0, -20], [10, 0], [25, -20]], 'net', 5, 'day-toc');
    for (let i = 0; i < 5; i++) {
      const a = -Math.PI / 2 + (i - 2) * 0.55, k = 1 + Math.sin(t * 6 + i) * 0.08;
      b.duong([[Math.cos(a) * 100 * k, Math.sin(a) * 100 * k - 30], [Math.cos(a) * 125 * k, Math.sin(a) * 125 * k - 30]], 'nhan', 7, 'tia' + i);
    }
  },
  tien: (b) => {
    b.hinh(H.tron(0, 0, 80, 40), { to: 'vang', id: 'xu' });
    b.hinh(H.tron(0, 0, 58, 32), { to: 'vang', id: 'xu2', rong: 4 });
    b.duong([[20, -32], [-10, -32], [-22, -18], [-10, -2], [12, 2], [22, 18], [10, 32], [-20, 32]], 'net', 8, 'S');
    b.duong([[0, -46], [0, 46]], 'net', 7, 'S2');
  },
  'dong-ho': (b, t) => {
    b.hinh(H.tron(0, 0, 85, 40), { to: 'the', id: 'mat-dh' });
    const a = t * 2;
    b.duong([[0, 0], [Math.sin(a) * 55, -Math.cos(a) * 55]], 'net', 8, 'kim1');
    b.duong([[0, 0], [Math.sin(a / 12) * 35, -Math.cos(a / 12) * 35]], 'nhan', 10, 'kim2');
    for (let i = 0; i < 12; i++) { const g = (i / 12) * Math.PI * 2; b.duong([[Math.sin(g) * 66, -Math.cos(g) * 66], [Math.sin(g) * 74, -Math.cos(g) * 74]], 'net', 5, 'v' + i); }
  },
  tim: (b, t) => { const k = 1 + Math.max(0, Math.sin(t * 7)) * 0.08; b.hinh(timPts(0, 0, 85 * k), { to: 'nhan', id: 'tim' }); },
  sao: (b) => b.hinh(H.daGiac(H.sao(0, 5, 95, 42), 8), { to: 'vang', id: 'sao' }),
  dung: (b) => { b.hinh(H.tron(0, 0, 85, 40), { to: 'tot', id: 'tron-dung' }); b.duong([[-38, 2], [-10, 30], [42, -28]], 'sang', 18, 'v'); },
  sai: (b) => { b.hinh(H.tron(0, 0, 85, 40), { to: 'xau', id: 'tron-sai' }); b.duong([[-32, -32], [32, 32]], 'sang', 18, 'x1'); b.duong([[32, -32], [-32, 32]], 'sang', 18, 'x2'); },
  dien: (b) => b.hinh(H.daGiac([[15, -95], [-55, 10], [-5, 10], [-20, 95], [55, -15], [5, -15]], 6), { to: 'vang', id: 'set' }),
  giot: (b) => b.hinh([...H.cong([0, -95], [30, -45], [65, -5], [65, 30], 10), ...H.cong([65, 30], [65, 75], [-65, 75], [-65, 30], 14), ...H.cong([-65, 30], [-65, -5], [-30, -45], [0, -95], 10)], { to: 'phu', id: 'giot' }),
  la: (b) => { b.hinh([...H.cong([-70, 70], [-90, -40], [20, -90], [85, -85], 16), ...H.cong([85, -85], [80, 0], [20, 80], [-70, 70], 16)], { to: 'tot', id: 'la' }); b.duong(H.cong([-70, 70], [-20, 20], [30, -30], [70, -70], 10), 'net', 5, 'gan'); },
  nha: (b) => { b.hinh(H.chuNhat(-60, -10, 120, 90, 10), { to: 'the', id: 'nha-than' }); b.hinh(H.daGiac([[-85, -5], [0, -85], [85, -5]], 10), { to: 'mai', id: 'nha-mai' }); b.hinh(H.chuNhat(-18, 30, 36, 50, 6), { to: 'phu', id: 'nha-cua' }); },
  'dien-thoai': (b) => { b.hinh(H.chuNhat(-50, -90, 100, 180, 20), { to: 'toi', id: 'dt' }); b.hinh(H.chuNhat(-38, -70, 76, 130, 8), { to: 'phu', id: 'mh', rong: 3 }); b.hinh(H.tron(0, 74, 7, 10), { to: 'sang', net: false, id: 'nut' }); },
  'gio-hang': (b) => { b.duong([[-90, -60], [-65, -60], [-40, 40], [60, 40]], 'net', 10, 'gh'); b.hinh(H.daGiac([[-60, -35], [80, -35], [60, 20], [-45, 20]], 6), { to: 'nhan', id: 'gio' }); b.hinh(H.tron(-30, 65, 14, 14), { to: 'toi', id: 'b1' }); b.hinh(H.tron(50, 65, 14, 14), { to: 'toi', id: 'b2' }); },
  qua: (b) => { b.hinh(H.chuNhat(-70, -20, 140, 100, 8), { to: 'nhan', id: 'hop' }); b.hinh(H.chuNhat(-80, -45, 160, 30, 8), { to: 'nhan', id: 'nap' }); b.hinh(H.chuNhat(-12, -45, 24, 125, 2), { to: 'vang', id: 'no' }); b.hinh(H.elip(-28, -62, 28, 16, 16), { to: 'vang', id: 'n1' }); b.hinh(H.elip(28, -62, 28, 16, 16), { to: 'vang', id: 'n2' }); },
  'nhiet-ke': (b, t) => { b.hinh(H.chuNhat(-20, -95, 40, 140, 20), { to: 'the', id: 'nk' }); b.hinh(H.tron(0, 60, 35, 24), { to: 'xau', id: 'bau' }); b.hinh(H.chuNhat(-8, -60 + Math.sin(t * 2) * 10, 16, 110, 8), { to: 'xau', net: false, id: 'cot' }); },
  'may-lanh': (b, t) => { b.hinh(H.chuNhat(-95, -50, 190, 75, 16), { to: 'the', id: 'ml' }); b.duong([[-70, 10], [70, 10]], 'net', 5, 'khe'); for (let i = 0; i < 3; i++) { const o = ((t * 40 + i * 20) % 60); b.duong(H.cong([-50 + i * 50, 35 + o * 0.6], [-60 + i * 50, 50 + o], [-40 + i * 50, 60 + o], [-50 + i * 50, 75 + o], 8), 'phu', 6, 'gio' + i); } },
  quat: (b, t) => { b.duong([[0, 0], [0, 85]], 'net', 10, 'than-quat'); b.hinh(H.chuNhat(-45, 80, 90, 18, 8), { to: 'toi', id: 'de' }); for (let i = 0; i < 3; i++) { const a = t * 8 + (i * Math.PI * 2) / 3; b.hinh(H.elip(Math.cos(a) * 35, Math.sin(a) * 35 - 20, 38, 18, 18).map(([x, y]) => [x, y]), { to: 'phu', id: 'canh' + i }); } b.hinh(H.tron(0, -20, 14, 14), { to: 'nhan', id: 'truc' }); },
  'o-cam': (b) => { b.hinh(H.chuNhat(-70, -70, 140, 140, 24), { to: 'the', id: 'oc' }); b.hinh(H.chuNhat(-30, -25, 14, 40, 6), { to: 'toi', net: false, id: 'l1' }); b.hinh(H.chuNhat(16, -25, 14, 40, 6), { to: 'toi', net: false, id: 'l2' }); },
  lua: (b, t) => { const k = 1 + Math.sin(t * 12) * 0.05; b.hinh([...H.cong([0, -95 * k], [40, -40], [75, 0], [60, 45], 12), ...H.cong([60, 45], [45, 90], [-45, 90], [-60, 45], 12), ...H.cong([-60, 45], [-75, 0], [-30, -30], [0, -95 * k], 12)], { to: 'nhan', id: 'lua' }); b.hinh([...H.cong([0, -20], [25, 10], [35, 30], [25, 55], 8), ...H.cong([25, 55], [10, 75], [-10, 75], [-25, 55], 8), ...H.cong([-25, 55], [-35, 30], [-20, 10], [0, -20], 8)], { to: 'vang', net: false, id: 'loi' }); },
  'may-giat': (b, t) => { b.hinh(H.chuNhat(-75, -90, 150, 180, 16), { to: 'the', id: 'mg' }); b.hinh(H.tron(0, 15, 50, 30), { to: 'phu', id: 'cua-mg' }); b.duong(H.cong([-30, 20 + Math.sin(t * 6) * 6], [-10, 0], [10, 40], [30, 20 - Math.sin(t * 6) * 6], 10), 'sang', 6, 'song'); b.duong([[-55, -65], [-20, -65]], 'net', 6, 'nut'); },
  'tu-lanh': (b) => { b.hinh(H.chuNhat(-55, -95, 110, 190, 14), { to: 'the', id: 'tl' }); b.duong([[-55, -30], [55, -30]], 'net', 6, 'chia'); b.duong([[-35, -70], [-35, -50]], 'net', 8, 'tay1'); b.duong([[-35, -10], [-35, 25]], 'net', 8, 'tay2'); },
  noi: (b, t) => { b.hinh(H.chuNhat(-80, -20, 160, 85, 20), { to: 'nhan', id: 'noi' }); b.hinh(H.chuNhat(-90, -35, 180, 20, 8), { to: 'toi', id: 'vung' }); for (let i = 0; i < 3; i++) { const o = (t * 30 + i * 25) % 50; b.duong(H.cong([-30 + i * 30, -45 - o], [-40 + i * 30, -60 - o], [-20 + i * 30, -70 - o], [-30 + i * 30, -85 - o], 8), 'phu', 5, 'hoi' + i); } },
  lich: (b) => { b.hinh(H.chuNhat(-80, -70, 160, 150, 14), { to: 'the', id: 'lich' }); b.hinh(H.chuNhat(-80, -70, 160, 42, 14), { to: 'nhan', id: 'dau-lich' }); for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) b.hinh(H.chuNhat(-60 + c * 32, -12 + r * 28, 20, 16, 3), { to: r === 1 && c === 2 ? 'nhan' : 'phu', net: false, id: 'o' + r + c, bong: false }); },
  'bieu-do': (b, t) => { b.duong([[-85, -85], [-85, 80], [90, 80]], 'net', 8, 'truc'); [40, 75, 110, 150].forEach((h, i) => { const hh = h * Math.min(1, t * 1.2 + 0.2); b.hinh(H.chuNhat(-65 + i * 38, 70 - hh, 26, hh, 4), { to: i === 3 ? 'tot' : 'phu', id: 'cot' + i }); }); },
  'kinh-lup': (b) => { b.duong([[30, 30], [85, 85]], 'net', 22, 'can'); b.hinh(H.tron(-15, -15, 60, 30), { to: 'the', id: 'kinh', mo: 0.95 }); },
  'canh-bao': (b) => { b.hinh(H.daGiac([[0, -90], [95, 80], [-95, 80]], 16), { to: 'vang', id: 'tg' }); b.duong([[0, -30], [0, 25]], 'net', 16, 'cham-than'); b.hinh(H.tron(0, 52, 9, 12), { to: 'net', net: false, id: 'ch' }); },
  'tui-tien': (b) => { b.hinh([...H.cong([-30, -45], [-110, 0], [-90, 90], [0, 90], 12), ...H.cong([0, 90], [90, 90], [110, 0], [30, -45], 12)], { to: 'vang', id: 'tui' }); b.hinh(H.daGiac([[-30, -45], [-45, -85], [45, -85], [30, -45]], 8), { to: 'vang', id: 'mieng-tui' }); b.duong([[-35, -45], [35, -45]], 'nhan', 10, 'day'); },
};

export const DS_BIEU_TUONG = Object.keys(B);

export function veBieuTuong(b, ten, cx, cy, r, t = 0, opt = {}) {
  const f = B[ten];
  if (!f || !(r > 0.5)) return;
  const ctx = b.ctx;
  ctx.save();
  ctx.translate(cx, cy);
  if (opt.quay) ctx.rotate(opt.quay);
  const s = r / 100;
  ctx.scale(s, s);
  b.tile = s;
  f(b, t);
  b.tile = 1;
  ctx.restore();
}
