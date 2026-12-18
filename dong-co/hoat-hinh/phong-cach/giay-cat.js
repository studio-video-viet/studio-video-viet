// Giấy Cắt Lớp: các lớp giấy màu chồng lên nhau, không viền, bóng mềm bên dưới.
import { tamGiay, phuHat } from '../engine/van.js';

const LOP = ['#F2C9A0', '#E9A27A', '#D97B5B'];
export default {
  id: 'giay-cat', ten: 'Giấy Cắt Lớp', moTa: 'Thủ công giấy nhiều lớp, đổ bóng mềm, dịu mắt.',
  mau: {
    nen: '#F6EBDD', chu: '#3D3530', chuThe: '#3D3530', chuNhan: '#FFFDF8', net: '#3D3530',
    than: '#F9C784', mai: '#E86F51', nhan: '#E86F51', phu: '#5FA8A0', sang: '#FFFDF8', ma: '#F4A6A0', toi: '#3D3530',
    the: '#FFFDF8', vang: '#F9C784', tot: '#6DB28B', xau: '#E86F51',
  },
  phong: { tieuDe: 'Mali', nang: 700, than: 'Mali', nangThan: 700 },
  but: { net: 0, to: 'giay', ve: 'tron', bong: { dx: 0, dy: 14, mau: 'rgba(60,40,20,0.30)', mo: 8 } },
  chu: { bong: { dx: 0, dy: 6, mau: 'rgba(60,40,20,0.22)' } },
  phuDe: { nen: 'rgba(61,53,48,0.85)', chu: '#FFFDF8', sang: '#F9C784' },
  chuyen: 'lat',
  nen(ctx, W, H, t) {
    ctx.drawImage(tamGiay(W, H, this.mau.nen), 0, 0);
    ctx.save();
    ctx.fillStyle = '#FBD9A8'; ctx.shadowColor = 'rgba(60,40,20,0.25)'; ctx.shadowBlur = 20; ctx.shadowOffsetY = 10;
    ctx.beginPath(); ctx.arc(860, 420, 150, 0, 7); ctx.fill();
    LOP.forEach((m, k) => {
      ctx.fillStyle = m;
      ctx.beginPath(); ctx.moveTo(0, H);
      const y0 = H * (0.70 + k * 0.08);
      for (let x = 0; x <= W; x += 30) ctx.lineTo(x, y0 + Math.sin(x * 0.006 + k * 2 + t * 0.4 * (k % 2 ? 1 : -1)) * (40 - k * 8));
      ctx.lineTo(W, H); ctx.closePath(); ctx.fill();
    });
    ctx.restore();
  },
  lopPhu(ctx, W, H, t) { phuHat(ctx, W, H, 0, 0.05); },
};
