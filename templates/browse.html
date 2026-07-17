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

// 載入所有衣物並提取自訂標籤
let allClothes = [];
let customTags = {
    category: new Set(),
    season: new Set(),
    style: new Set(),
    color: new Set()
};

async function loadAllClothes() {
    try {
        const response = await fetch('/browse', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({})
        });
        allClothes = await response.json();
        
        // 提取所有標籤
        allClothes.forEach(item => {
            if (item.category) customTags.category.add(item.category);
            if (item.season) customTags.season.add(item.season);
            if (item.style) customTags.style.add(item.style);
            if (item.main_color) customTags.color.add(item.main_color);
        });
        
        // 動態新增自訂標籤按鈕
        addCustomTagButtons();
        searchClothes();
    } catch (error) {
        console.error('載入失敗：', error);
    }
}

function addCustomTagButtons() {
    const filterGroups = document.querySelectorAll('.filter-group');
    
    filterGroups.forEach(group => {
        const label = group.querySelector('label').textContent;
        const tagButtons = group.querySelector('.tag-buttons');
        const existingTags = Array.from(tagButtons.querySelectorAll('.tag-btn')).map(btn => btn.dataset.value);
        
        let field = '';
        if (label === '類型') field = 'category';
        else if (label === '季節') field = 'season';
        else if (label === '風格') field = 'style';
        else if (label === '顏色') field = 'color';
        
        if (field && customTags[field]) {
            customTags[field].forEach(tag => {
                if (!existingTags.includes(tag)) {
                    const btn = document.createElement('button');
                    btn.className = 'tag-btn';
                    btn.dataset.filter = field;
                    btn.dataset.value = tag;
                    btn.textContent = tag;
                    btn.style.background = '#f0f0f0';
                    btn.addEventListener('click', handleTagClick);
                    tagButtons.appendChild(btn);
                }
            });
        }
    });
}

function handleTagClick() {
    const filterType = this.dataset.filter;
    const value = this.dataset.value;
    
    document.querySelectorAll(`.tag-btn[data-filter="${filterType}"]`).forEach(b => {
        b.classList.remove('active');
    });
    
    if (filters[filterType] === value) {
        filters[filterType] = null;
    } else {
        this.classList.add('active');
        filters[filterType] = value;
    }
    
    updateFilters();
    searchClothes();
}

tagButtons.forEach(btn => {
    btn.addEventListener('click', handleTagClick);
});

clearBtn.addEventListener('click', () => {
    document.querySelectorAll('.tag-btn').forEach(btn => btn.classList.remove('active'));
    filters = { category: null, season: null, style: null, color: null };
    updateFilters();
    searchClothes();
});

function updateFilters() {
    const activeTags = Object.entries(filters)
        .filter(([key, value]) => value !== null)
        .map(([key, value]) => `<span class="tag">${value}</span>`)
        .join('');
    
    selectedFilters.innerHTML = activeTags || '<p style="color: #999;">未選擇任何篩選</p>';
}

async function searchClothes() {
    try {
        const response = await fetch('/browse', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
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
                <img src="/uploads/${item.filename}" alt="衣物" loading="lazy">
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
loadAllClothes();
