// Bản Vẽ Kỹ Thuật: nền xanh lưới ô, nét trắng, tô gạch chéo, khung tên góc dưới.
import { phuHat } from '../engine/van.js';

export default {
  id: 'ban-ve', ten: 'Bản Vẽ Kỹ Thuật', moTa: 'Bản vẽ xanh kiểu kỹ sư, hợp giải thích cấu tạo, so sánh thông số.',
  mau: {
    nen: '#0E4C92', chu: '#EAF4FF', chuThe: '#EAF4FF', chuNhan: '#0E4C92', net: '#EAF4FF',
    than: '#EAF4FF', mai: '#FFD166', nhan: '#FFD166', phu: '#9AD1FF', sang: '#EAF4FF', ma: '#9AD1FF', toi: '#EAF4FF',
    the: '#0E4C92', vang: '#FFD166', tot: '#8EF0B0', xau: '#FF9B85',
  },
  phong: { tieuDe: 'Chakra', nang: 700, than: 'Chakra', nangThan: 700 },
  but: { toNut: 'phang', net: 4, to: 'gach', ve: 'tron' },
  phuDe: { nen: 'rgba(7,40,80,0.9)', chu: '#EAF4FF', sang: '#FFD166' },
  chuyen: 'xoe',
  nen(ctx, W, H, t, c, i) {
    ctx.fillStyle = this.mau.nen; ctx.fillRect(0, 0, W, H);
    ctx.strokeStyle = 'rgba(234,244,255,0.10)'; ctx.lineWidth = 1;
    for (let x = 0; x < W; x += 30) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke(); }
    for (let y = 0; y < H; y += 30) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke(); }
    ctx.strokeStyle = 'rgba(234,244,255,0.22)'; ctx.lineWidth = 2;
    for (let x = 0; x < W; x += 150) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke(); }
    for (let y = 0; y < H; y += 150) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke(); }
    ctx.strokeStyle = '#EAF4FF'; ctx.lineWidth = 3; ctx.strokeRect(36, 36, W - 72, H - 72);
    // khung tên
    ctx.strokeRect(W - 400, H - 160, 364, 124);
    ctx.font = "700 26px 'Chakra'"; ctx.fillStyle = '#EAF4FF'; ctx.textBaseline = 'middle';
    ctx.fillText('STUDIO VIDEO VIỆT', W - 380, H - 130); ctx.fillText('BẢN VẼ SỐ ' + String(i + 1).padStart(2, '0'), W - 380, H - 90);
    ctx.fillText('TỈ LỆ 1:1', W - 380, H - 56);
  },
  lopPhu(ctx, W, H, t) { phuHat(ctx, W, H, t, 0.05); },
};
