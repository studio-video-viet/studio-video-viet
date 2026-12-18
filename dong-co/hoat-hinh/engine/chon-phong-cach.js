// Chọn phong cách theo nội dung kịch bản (luật trong phong-cach/chon.json). Python dùng cùng luật trong lam-video.py.
export function chonPhongCach(kb, luat) {
  if (kb.phong_cach && kb.phong_cach !== 'tu-dong') return kb.phong_cach;
  const van = [kb.tieu_de, kb.chu_de, ...kb.canh.flatMap((c) => [c.chu, c.loi])].filter(Boolean).join(' ').toLowerCase();
  const dem = (k) => { const re = new RegExp(`(^|[^\\p{L}])${k.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}(?=$|[^\\p{L}])`, 'gu'); return (van.match(re) || []).length; };
  let tot = null;
  for (const l of luat.luat) {
    const n = l.tu_khoa.reduce((s, k) => s + dem(k), 0);
    if (n > 0 && (!tot || n > tot.n || (n === tot.n && l.diem > tot.diem))) tot = { ...l, n };
  }
  return tot ? tot.phong_cach : luat.mac_dinh;
}
