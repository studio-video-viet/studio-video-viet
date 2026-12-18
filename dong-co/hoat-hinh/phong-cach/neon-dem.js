// Neon Đêm: nền tối, mọi nét phát sáng, sàn lưới tím hồng kiểu thập niên 80.
import { rgba } from '../engine/lib.js';
import { vienToi, phuHat } from '../engine/van.js';

export default {
  id: 'neon-dem', ten: 'Neon Đêm', moTa: 'Đèn neon phát sáng trên nền tối, nhịp nhanh, hợp video giật tít.',
  mau: {
    nen: '#0B0B1E', chu: '#FFFFFF', chuThe: '#FFFFFF', chuNhan: '#0B0B1E', net: '#FF4FD8',
    than: '#FFD23F', mai: '#FF4FD8', nhan: '#FF4FD8', phu: '#3DF5FF', sang: '#E8FDFF', ma: '#FF8AD8', toi: '#3DF5FF',
    the: '#7C5CFF', vang: '#FFD23F', tot: '#4DFF9A', xau: '#FF4F6D',
  },
  phong: { tieuDe: 'Bungee', nang: 400, than: 'Chakra', nangThan: 700 },
  but: { toNut: 'phang', net: 6, to: 'bong-sang', ve: 'sang', netTheoTo: true },
  chu: { sang: 34 },
  phuDe: { nen: 'rgba(11,11,30,0.85)', chu: '#FFFFFF', sang: '#3DF5FF' },
  chuyen: 'chop',
  nen(ctx, W, H, t) {
    const g = ctx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, '#0B0B1E'); g.addColorStop(0.6, '#24103F'); g.addColorStop(1, '#0B0B1E');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    // mặt trời sọc
    ctx.save(); ctx.beginPath(); ctx.arc(W / 2, H * 0.6, 330, Math.PI, 0); ctx.clip();
    const s = ctx.createLinearGradient(0, H * 0.6 - 330, 0, H * 0.6); s.addColorStop(0, '#FFD23F'); s.addColorStop(1, '#FF4FD8');
    ctx.globalAlpha = 0.35; ctx.fillStyle = s; ctx.fillRect(0, 0, W, H);
    ctx.globalAlpha = 1; ctx.fillStyle = '#1A0E33';
    for (let k = 0; k < 7; k++) ctx.fillRect(0, H * 0.6 - 30 - k * 42, W, 6 + k * 1.5);
    ctx.restore();
    const y0 = H * 0.6;
    ctx.save(); ctx.strokeStyle = rgba('#FF4FD8', 0.55); ctx.lineWidth = 3; ctx.shadowColor = '#FF4FD8'; ctx.shadowBlur = 12;
    for (let k = 0; k < 16; k++) { const p = (k + (t * 1.5) % 1) / 16; const y = y0 + Math.pow(p, 2) * (H - y0); ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke(); }
    for (let k = -12; k <= 12; k++) { ctx.beginPath(); ctx.moveTo(W / 2 + k * 14, y0); ctx.lineTo(W / 2 + k * 200, H); ctx.stroke(); }
    ctx.restore();
  },
  lopPhu(ctx, W, H, t) { vienToi(ctx, W, H, 0.55); phuHat(ctx, W, H, t, 0.05); },
};
