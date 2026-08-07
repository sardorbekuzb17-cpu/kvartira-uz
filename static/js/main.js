function toggleMobileMenu() {
    document.getElementById('mobileMenu').classList.toggle('active');
}

function toggleFilters() {
    document.querySelector('.advanced-filters').classList.toggle('active');
}

function toggleFeature(el) {
    el.classList.toggle('checked');
}

let currentImage = 0;
function changeImage(index) {
    currentImage = index;
    const mainImg = document.getElementById('mainImage');
    const thumbs = document.querySelectorAll('.gallery-thumb');
    if (mainImg && thumbs[index]) {
        mainImg.src = thumbs[index].querySelector('img').src;
        thumbs.forEach((t, i) => t.classList.toggle('active', i === index));
    }
}

function toggleLike(btn) {
    btn.classList.toggle('liked');
    const icon = btn.querySelector('i');
    if (btn.classList.contains('liked')) {
        icon.classList.remove('far');
        icon.classList.add('fas');
    } else {
        icon.classList.remove('fas');
        icon.classList.add('far');
    }
}

function shareHouse() {
    if (navigator.share) {
        navigator.share({ title: document.title, url: window.location.href });
    } else {
        navigator.clipboard.writeText(window.location.href);
        showFlash('Link nusxalandi!', 'info');
    }
}

function showDeleteModal(id) {
    const modal = document.createElement('div');
    modal.className = 'modal-overlay';
    modal.onclick = (e) => { if (e.target === modal) modal.remove(); };
    modal.innerHTML = `
        <div class="modal">
            <h3><i class="fas fa-trash" style="color:var(--danger)"></i> Uyni o'chirish</h3>
            <p>Haqiqatan ham bu e'lonni o'chirmoqchimisiz? Bu amalni bekor qilib bo'lmaydi.</p>
            <div class="modal-actions">
                <button class="btn btn-outline" onclick="this.closest('.modal-overlay').remove()" style="flex:1">Bekor qilish</button>
                <a href="/delete-house/${id}" class="btn btn-danger" style="flex:1;justify-content:center">O'chirish</a>
            </div>
        </div>
    `;
    document.body.appendChild(modal);
}

function showFlash(message, type = 'info') {
    const container = document.querySelector('.flash-messages') || (() => {
        const d = document.createElement('div');
        d.className = 'flash-messages';
        document.body.appendChild(d);
        return d;
    })();
    const flash = document.createElement('div');
    flash.className = `flash flash-${type}`;
    flash.innerHTML = `<span>${message}</span><button onclick="this.parentElement.remove()"><i class="fas fa-times"></i></button>`;
    container.appendChild(flash);
    setTimeout(() => flash.remove(), 5000);
}

function liveSearch(query) {
    if (query.length < 2) {
        document.getElementById('searchResults').style.display = 'none';
        return;
    }
    fetch(`/api/search?q=${encodeURIComponent(query)}`)
        .then(r => r.json())
        .then(data => {
            const container = document.getElementById('searchResults');
            if (data.length === 0) {
                container.innerHTML = '<div style="padding:16px;color:var(--gray);text-align:center">Hech narsa topilmadi</div>';
            } else {
                container.innerHTML = data.map(h => `
                    <a href="/house/${h.id}" style="display:flex;align-items:center;gap:12px;padding:12px 16px;transition:all 0.2s;border-radius:10px;text-decoration:none;color:inherit">
                        <img src="${h.images.split(',')[0]}" style="width:60px;height:50px;border-radius:8px;object-fit:cover">
                        <div style="flex:1;min-width:0">
                            <div style="font-weight:600;font-size:0.95rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${h.title}</div>
                            <div style="font-size:0.8rem;color:var(--gray)">${h.city} · ${h.rooms} xona · ${h.area}m²</div>
                        </div>
                        <div style="font-weight:700;color:var(--primary);white-space:nowrap">$${h.price.toLocaleString()}</div>
                    </a>
                `).join('');
            }
            container.style.display = 'block';
        });
}

document.addEventListener('DOMContentLoaded', () => {
    setTimeout(() => {
        document.querySelectorAll('.flash').forEach(f => f.remove());
    }, 5000);

    document.addEventListener('click', (e) => {
        const sr = document.getElementById('searchResults');
        if (sr && !e.target.closest('.search-box')) {
            sr.style.display = 'none';
        }
    });
});
