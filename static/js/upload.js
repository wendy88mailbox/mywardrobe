const dropZone = document.getElementById('dropZone');
const fileInput = document.getElementById('fileInput');
const uploadForm = document.getElementById('uploadForm');
const preview = document.getElementById('preview');
const previewImage = document.getElementById('previewImage');
const uploadBtn = document.getElementById('uploadBtn');
const changeBtn = document.getElementById('changeBtn');
const loading = document.getElementById('loading');
const classification = document.getElementById('classification');

// 點擊上傳區域
dropZone.addEventListener('click', () => fileInput.click());

// 拖曳上傳
dropZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    dropZone.style.background = '#f5f7ff';
});

dropZone.addEventListener('dragleave', () => {
    dropZone.style.background = '';
});

dropZone.addEventListener('drop', (e) => {
    e.preventDefault();
    dropZone.style.background = '';
    const file = e.dataTransfer.files[0];
    if (file) handleFile(file);
});

// 選擇檔案
fileInput.addEventListener('change', (e) => {
    const file = e.target.files[0];
    if (file) handleFile(file);
});

// 更換照片
changeBtn.addEventListener('click', () => {
    fileInput.click();
});

// 處理檔案
function handleFile(file) {
    if (!file.type.startsWith('image/')) {
        alert('請選擇圖片檔案！');
        return;
    }

    const reader = new FileReader();
    reader.onload = (e) => {
        previewImage.src = e.target.result;
        dropZone.style.display = 'none';
        preview.style.display = 'block';
        uploadBtn.style.display = 'block';
    };
    reader.readAsDataURL(file);
}

// 上傳表單
uploadForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const formData = new FormData();
    formData.append('file', fileInput.files[0]);
    
    // 顯示載入動畫
    uploadBtn.style.display = 'none';
    loading.style.display = 'block';
    
    try {
        const response = await fetch('/upload', {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        
        loading.style.display = 'none';
        
        if (result.success) {
            // 顯示分類結果
            classification.style.display = 'block';
            document.getElementById('categoryTag').textContent = result.classification.category;
            document.getElementById('seasonTag').textContent = result.classification.season;
            document.getElementById('styleTag').textContent = result.classification.style;
            document.getElementById('colorTag').textContent = result.classification.main_color;
            
            // 3 秒後跳轉
            setTimeout(() => {
                window.location.href = '/wardrobe';
            }, 3000);
        } else {
            alert('上傳失敗：' + result.error);
            uploadBtn.style.display = 'block';
        }
    } catch (error) {
        loading.style.display = 'none';
        alert('上傳失敗：' + error.message);
        uploadBtn.style.display = 'block';
    }
});
