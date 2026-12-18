// Sổ Tay Kẻ Ô: giấy kẻ dòng, nét bút bi xanh, tô bút dạ quang lệch ra ngoài.
import { tamGiay, phuHat } from '../engine/van.js';

export default {
  id: 'so-tay', ten: 'Sổ Tay Bút Bi', moTa: 'Ghi chép học trò: giấy kẻ, bút bi xanh, dạ quang.',
  mau: {
    nen: '#FDFBF4', chu: '#1F3B8C', chuThe: '#1F3B8C', chuNhan: '#FFFFFF', net: '#1F3B8C',
    than: '#FFE94D', mai: '#FF7FB0', nhan: '#E5484D', phu: '#5BD1C2', sang: '#FFFFFF', ma: '#FFB3C8', toi: '#1F3B8C',
    the: '#FFFFFF', vang: '#FFE94D', tot: '#7BE07B', xau: '#FF7FB0',
  },
  phong: { tieuDe: 'Pangolin', nang: 400, than: 'Pangolin', nangThan: 400 },
  but: { net: 5, rung: 1.3, soi: 10, to: 'but-da', ve: 'muc' },
  phuDe: { nen: 'rgba(31,59,140,0.88)', chu: '#FFFFFF', sang: '#FFE94D' },
  chuyen: 'lat',
  nen(ctx, W, H) {
    ctx.drawImage(tamGiay(W, H, this.mau.nen, 4, 900), 0, 0);
    ctx.strokeStyle = 'rgba(80,140,220,0.35)'; ctx.lineWidth = 2;
    for (let y = 120; y < H; y += 64) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke(); }
    ctx.strokeStyle = 'rgba(229,72,77,0.5)'; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.moveTo(110, 0); ctx.lineTo(110, H); ctx.stroke();
    ctx.fillStyle = '#E9E4D6';
    for (const y of [380, 960, 1540]) { ctx.beginPath(); ctx.arc(50, y, 22, 0, 7); ctx.fill(); }
  },
  lopPhu(ctx, W, H, t) { phuHat(ctx, W, H, 0, 0.04); },
};
