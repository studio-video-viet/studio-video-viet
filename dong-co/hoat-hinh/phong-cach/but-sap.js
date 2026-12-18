// Bút Sáp Bé Con: tô sáp màu nguệch ngoạc trên giấy trắng, nét sôi như tranh trẻ con.
import { tamGiay, phuHat } from '../engine/van.js';
import { But, H } from '../engine/but.js';

export default {
  id: 'but-sap', ten: 'Bút Sáp Bé Con', moTa: 'Tranh sáp màu của bé, nét sôi, hợp nội dung gia đình, con nhỏ.',
  mau: {
    nen: '#FFFDF7', chu: '#26313B', chuThe: '#26313B', chuNhan: '#FFFFFF', net: '#26313B',
    than: '#FFCF4A', mai: '#F2552C', nhan: '#F2552C', phu: '#2E9BD6', sang: '#FFFFFF', ma: '#FF8FA3', toi: '#26313B',
    the: '#FFFFFF', vang: '#FFCF4A', tot: '#4CB944', xau: '#F2552C',
  },
  phong: { tieuDe: 'Mali', nang: 700, than: 'Mali', nangThan: 700 },
  but: { net: 6, rung: 3, soi: 6, to: 'sap', ve: 'sap' },
  phuDe: { nen: 'rgba(38,49,59,0.85)', chu: '#FFFFFF', sang: '#FFCF4A' },
  chuyen: 'xoe',
  nen(ctx, W, Hh, t) {
    ctx.drawImage(tamGiay(W, Hh, this.mau.nen, 9, 1200), 0, 0);
    const b = new But(ctx, this, t);
    ctx.save(); ctx.globalAlpha = 0.5;
    b.hinh(H.tron(120, 330, 90, 30), { to: 'vang', id: 'mat-troi' });
    for (let k = 0; k < 8; k++) { const a = k * 0.785 + t * 0.3; b.duong([[120 + Math.cos(a) * 115, 330 + Math.sin(a) * 115], [120 + Math.cos(a) * 160, 330 + Math.sin(a) * 160]], 'vang', 8, 'tia' + k); }
    b.hinh([...H.elip(900, 300, 110, 45, 20)], { to: 'phu', id: 'may' });
    b.hinh([[0, Hh - 140], ...Array.from({ length: 13 }, (_, k) => [k * 90, Hh - 160 + Math.sin(k) * 20]), [W, Hh], [0, Hh]], { to: 'tot', id: 'co' });
    ctx.restore();
  },
  lopPhu(ctx, W, H, t) { phuHat(ctx, W, H, t, 0.06, 6); },
};
