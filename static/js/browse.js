const tagButtons = document.querySelectorAll('.tag-btn');
const selectedFilters = document.getElementById('selectedFilters');
const clothesGrid = document.getElementById('clothesGrid');
const resultCount = document.getElementById('resultCount');
const clearBtn = document.getElementById('clearBtn');

let filters = {
    category: null,
    season: null,
    style: null,
    color: null
};

// 標籤按鈕點擊
tagButtons.forEach(btn => {
    btn.addEventListener('click', () => {
        const filterType = btn.dataset.filter;
        const value = btn.dataset.value;
        
        // 移除同類型其他按鈕的 active
        tagButtons.forEach(b => {
            if (b.dataset.filter === filterType && b !== btn) {
                b.classList.remove('active');
            }
        });
        
        // 切換當前按鈕
        if (btn.classList.contains('active')) {
            btn.classList.remove('active');
            filters[filterType] = null;
        } else {
            btn.classList.add('active');
            filters[filterType] = value;
        }
        
        updateFilters();
        searchClothes();
    });
});

// 清除篩選
clearBtn.addEventListener('click', () => {
    tagButtons.forEach(btn => btn.classList.remove('active'));
    filters = { category: null, season: null, style: null, color: null };
    updateFilters();
    searchClothes();
});

// 更新選中的篩選標籤
function updateFilters() {
    const activeTags = Object.entries(filters)
        .filter(([key, value]) => value !== null)
        .map(([key, value]) => `<span class="tag">${value}</span>`)
        .join('');
    
    selectedFilters.innerHTML = activeTags || '<p style="color: #999;">未選擇任何篩選</p>';
}

// 搜尋衣物
async function searchClothes() {
    try {
        const response = await fetch('/browse', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(filters)
        });
        
        const clothes = await response.json();
        
        resultCount.textContent = clothes.length;
        
        if (clothes.length === 0) {
            clothesGrid.innerHTML = '<div class="empty-state"><p>沒有符合條件的衣物</p></div>';
            return;
        }
        
        clothesGrid.innerHTML = clothes.map(item => `
            <div class="cloth-card">
                <img src="/static/uploads/${item.filename}" alt="衣物">
                <div class="cloth-info">
                    <div class="tags">
                        <span class="tag">${item.category}</span>
                        <span class="tag">${item.season}</span>
                        <span class="tag">${item.style}</span>
                        <span class="tag color-tag">${item.main_color}</span>
                    </div>
                </div>
            </div>
        `).join('');
        
    } catch (error) {
        console.error('搜尋失敗：', error);
    }
}

// 初始載入
updateFilters();
searchClothes();
