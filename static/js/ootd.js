const recommendBtn = document.getElementById('recommendBtn');
const occasionSelect = document.getElementById('occasionSelect');
const customRequirements = document.getElementById('customRequirements');
const luckyCard = document.getElementById('luckyCard');
const luckyMessage = document.getElementById('luckyMessage');
const outfitResult = document.getElementById('outfitResult');
const outfitItems = document.getElementById('outfitItems');
const regenerateBtn = document.getElementById('regenerateBtn');

// 推薦 OOTD
async function recommendOutfit() {
    const occasion = occasionSelect.value;
    const requirements = customRequirements.value;
    
    recommendBtn.disabled = true;
    recommendBtn.textContent = '🎲 推薦中...';
    
    try {
        const response = await fetch('/ootd', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                occasion: occasion,
                requirements: requirements
            })
        });
        
        const result = await response.json();
        
        if (result.error) {
            alert(result.error);
            return;
        }
        
        // 顯示幸運色
        luckyMessage.innerHTML = `
            <div style="font-size: 2em; margin: 10px 0;">
                🌟 ${result.message}
            </div>
            <p>場合：${result.occasion}</p>
        `;
        
        // 顯示推薦穿搭
        outfitItems.innerHTML = result.items.map(item => `
            <div class="cloth-card">
                <img src="/static/uploads/${item.filename}" alt="衣物">
                <div class="cloth-info">
                    <div class="tags">
                        <span class="tag">${item.category}</span>
                        <span class="tag">${item.style}</span>
                        <span class="tag color-tag">${item.main_color}</span>
                    </div>
                </div>
            </div>
        `).join('');
        
        outfitResult.style.display = 'block';
        
    } catch (error) {
        alert('推薦失敗：' + error.message);
    } finally {
        recommendBtn.disabled = false;
        recommendBtn.textContent = '🎲 推薦今日穿搭';
    }
}

recommendBtn.addEventListener('click', recommendOutfit);
regenerateBtn.addEventListener('click', recommendOutfit);
