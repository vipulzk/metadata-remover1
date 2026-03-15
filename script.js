// State management
let images = [];
let processedCount = 0;
let totalMetadataRemoved = 0;

// DOM Elements
const uploadArea = document.getElementById('uploadArea');
const fileInput = document.getElementById('fileInput');
const imagesSection = document.getElementById('imagesSection');
const imagesGrid = document.getElementById('imagesGrid');
const statsSection = document.getElementById('statsSection');
const processAllBtn = document.getElementById('processAllBtn');
const downloadAllBtn = document.getElementById('downloadAllBtn');
const clearAllBtn = document.getElementById('clearAllBtn');

// Stats elements
const totalImagesEl = document.getElementById('totalImages');
const processedImagesEl = document.getElementById('processedImages');
const totalMetadataEl = document.getElementById('totalMetadata');

// Initialize
init();

function init() {
    // Upload area click
    uploadArea.addEventListener('click', () => fileInput.click());

    // File input change
    fileInput.addEventListener('change', handleFileSelect);

    // Drag and drop
    uploadArea.addEventListener('dragover', handleDragOver);
    uploadArea.addEventListener('dragleave', handleDragLeave);
    uploadArea.addEventListener('drop', handleDrop);

    // Buttons
    processAllBtn.addEventListener('click', processAllImages);
    downloadAllBtn.addEventListener('click', downloadAllImages);
    clearAllBtn.addEventListener('click', clearAll);
}

function handleDragOver(e) {
    e.preventDefault();
    uploadArea.classList.add('dragging');
}

function handleDragLeave(e) {
    e.preventDefault();
    uploadArea.classList.remove('dragging');
}

function handleDrop(e) {
    e.preventDefault();
    uploadArea.classList.remove('dragging');

    const files = Array.from(e.dataTransfer.files);
    handleFiles(files);
}

function handleFileSelect(e) {
    const files = Array.from(e.target.files);
    handleFiles(files);
}

function handleFiles(files) {
    // Filter for images only
    const imageFiles = files.filter(file =>
        file.type === 'image/jpeg' ||
        file.type === 'image/jpg' ||
        file.type === 'image/png' ||
        file.type === 'image/webp'
    );

    if (imageFiles.length === 0) {
        alert('Please select valid image files (JPEG, JPG, PNG, or WebP)');
        return;
    }

    imageFiles.forEach(file => {
        const imageId = `img-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
        const imageData = {
            id: imageId,
            file: file,
            name: file.name,
            size: file.size,
            metadata: {},
            metadataCount: 0,
            processed: false,
            cleanBlob: null,
            preview: null
        };

        images.push(imageData);
        extractMetadata(imageData);
    });

    updateUI();
    updateStats();
}

async function extractMetadata(imageData) {
    return new Promise((resolve) => {
        const reader = new FileReader();

        reader.onload = function (e) {
            const img = new Image();
            img.onload = function () {
                imageData.preview = e.target.result;

                // Use EXIF.js to extract real metadata
                EXIF.getData(img, function () {
                    const allTags = EXIF.getAllTags(this);
                    imageData.metadata = allTags;
                    imageData.metadataCount = Object.keys(allTags).length;

                    // Extract additional metadata
                    const additionalData = extractAdditionalMetadata(imageData.file);
                    Object.assign(imageData.metadata, additionalData);
                    imageData.metadataCount = Object.keys(imageData.metadata).length;

                    updateImageCard(imageData);
                    resolve();
                });
            };
            img.src = e.target.result;
        };

        reader.readAsDataURL(imageData.file);
    });
}

function extractAdditionalMetadata(file) {
    // Extract file-level metadata
    const metadata = {};

    if (file.lastModified) {
        metadata['FileModifiedDate'] = new Date(file.lastModified).toISOString();
    }

    if (file.type) {
        metadata['MIMEType'] = file.type;
    }

    metadata['FileSize'] = file.size;
    metadata['FileName'] = file.name;

    return metadata;
}

function createImageCard(imageData) {
    const card = document.createElement('div');
    card.className = 'image-card';
    card.id = imageData.id;
    card.style.animationDelay = `${images.indexOf(imageData) * 0.1}s`;

    const metadataCount = imageData.metadataCount;
    const metadataList = Object.entries(imageData.metadata)
        .map(([key, value]) => {
            let displayValue = value;
            if (typeof value === 'object') {
                displayValue = JSON.stringify(value);
            }
            return `<div class="metadata-item"><strong>${key}:</strong> ${displayValue}</div>`;
        })
        .join('');

    card.innerHTML = `
        <img class="image-preview" src="${imageData.preview || ''}" alt="${imageData.name}">
        <div class="image-info">
            <div class="image-name" title="${imageData.name}">${imageData.name}</div>
            <div class="image-size">${formatFileSize(imageData.size)}</div>
            
            <div class="metadata-info">
                <div class="metadata-count">${metadataCount} metadata fields found</div>
                ${metadataCount > 0 ? `
                    <div class="metadata-list">${metadataList}</div>
                ` : '<div style="color: var(--text-tertiary); font-size: 0.85rem;">No metadata detected</div>'}
            </div>
            
            <div class="status-badge status-pending" data-status="pending">
                ⏳ Pending
            </div>
            
            <div class="image-actions">
                <button class="btn btn-primary btn-small" onclick="processSingleImage('${imageData.id}')">
                    <svg width="14" height="14" viewBox="0 0 18 18" fill="none">
                        <path d="M13 3L15 5L13 7M5 15L3 13L5 11M15 5H9C6.79086 5 5 6.79086 5 9V9M3 13H9C11.2091 13 13 11.2091 13 9V9" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
                    </svg>
                    Clean
                </button>
                <button class="btn btn-secondary btn-small" onclick="removeImage('${imageData.id}')" style="flex: 0;">
                    <svg width="14" height="14" viewBox="0 0 18 18" fill="none">
                        <path d="M3 5H15M7 8V13M11 8V13M4 5L5 15C5 15.5523 5.44772 16 6 16H12C12.5523 16 13 15.5523 13 15L14 5M7 5V3C7 2.44772 7.44772 2 8 2H10C10.5523 2 11 2.44772 11 3V5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
                    </svg>
                </button>
            </div>
        </div>
    `;

    return card;
}

function updateImageCard(imageData) {
    const existingCard = document.getElementById(imageData.id);
    if (existingCard) {
        existingCard.replaceWith(createImageCard(imageData));
    } else {
        imagesGrid.appendChild(createImageCard(imageData));
    }
}

async function processSingleImage(imageId) {
    const imageData = images.find(img => img.id === imageId);
    if (!imageData || imageData.processed) return;

    updateImageStatus(imageId, 'processing', '⚙️ Processing...');

    try {
        // Remove metadata by re-encoding the image
        const cleanBlob = await removeMetadataAdvanced(imageData.file);
        imageData.cleanBlob = cleanBlob;
        imageData.processed = true;
        processedCount++;
        totalMetadataRemoved += imageData.metadataCount;

        updateImageStatus(imageId, 'complete', '✅ Clean');
        addDownloadButton(imageId);
        updateStats();

        // Check if all processed to show download all button
        if (processedCount === images.length) {
            downloadAllBtn.style.display = 'inline-flex';
        }
    } catch (error) {
        console.error('Error processing image:', error);
        updateImageStatus(imageId, 'error', '❌ Error');
    }
}

async function removeMetadataAdvanced(file) {
    return new Promise((resolve, reject) => {
        const reader = new FileReader();

        reader.onload = function (e) {
            const img = new Image();

            img.onload = function () {
                try {
                    // Create canvas and draw image (this strips ALL metadata)
                    const canvas = document.createElement('canvas');
                    const ctx = canvas.getContext('2d', {
                        alpha: true,
                        desynchronized: false,
                        colorSpace: 'srgb'
                    });

                    // Preserve original dimensions
                    canvas.width = img.naturalWidth || img.width;
                    canvas.height = img.naturalHeight || img.height;

                    // Clear canvas first
                    ctx.clearRect(0, 0, canvas.width, canvas.height);

                    // Draw image with high quality
                    ctx.imageSmoothingEnabled = true;
                    ctx.imageSmoothingQuality = 'high';
                    ctx.drawImage(img, 0, 0, canvas.width, canvas.height);

                    // Determine output format
                    let outputType = 'image/jpeg';
                    let quality = 0.95;

                    if (file.type === 'image/png') {
                        outputType = 'image/png';
                        quality = 1.0;
                    } else if (file.type === 'image/webp') {
                        outputType = 'image/webp';
                        quality = 0.95;
                    }

                    // Convert to blob without ANY metadata
                    canvas.toBlob((blob) => {
                        if (blob) {
                            resolve(blob);
                        } else {
                            reject(new Error('Failed to create blob'));
                        }
                    }, outputType, quality);
                } catch (error) {
                    reject(error);
                }
            };

            img.onerror = () => reject(new Error('Failed to load image'));
            img.src = e.target.result;
        };

        reader.onerror = () => reject(new Error('Failed to read file'));
        reader.readAsDataURL(file);
    });
}

function updateImageStatus(imageId, status, text) {
    const card = document.getElementById(imageId);
    if (!card) return;

    const badge = card.querySelector('.status-badge');
    badge.className = `status-badge status-${status}`;
    badge.textContent = text;
    badge.setAttribute('data-status', status);
}

function addDownloadButton(imageId) {
    const card = document.getElementById(imageId);
    if (!card) return;

    const imageData = images.find(img => img.id === imageId);
    const actionsDiv = card.querySelector('.image-actions');

    // Replace the clean button with download button
    actionsDiv.innerHTML = `
        <button class="btn btn-primary btn-small" onclick="downloadImage('${imageId}')">
            <svg width="14" height="14" viewBox="0 0 18 18" fill="none">
                <path d="M9 3V11M9 11L6 8M9 11L12 8M3 13V14C3 14.5523 3.44772 15 4 15H14C14.5523 15 15 14.5523 15 14V13" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
            Download
        </button>
        <button class="btn btn-secondary btn-small" onclick="removeImage('${imageId}')" style="flex: 0;">
            <svg width="14" height="14" viewBox="0 0 18 18" fill="none">
                <path d="M3 5H15M7 8V13M11 8V13M4 5L5 15C5 15.5523 5.44772 16 6 16H12C12.5523 16 13 15.5523 13 15L14 5M7 5V3C7 2.44772 7.44772 2 8 2H10C10.5523 2 11 2.44772 11 3V5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
        </button>
    `;
}

function downloadImage(imageId) {
    const imageData = images.find(img => img.id === imageId);
    if (!imageData || !imageData.cleanBlob) {
        console.error('No clean blob available for download');
        return;
    }

    try {
        // Create clean filename
        const extension = imageData.name.split('.').pop();
        const nameWithoutExt = imageData.name.replace(/\.[^/.]+$/, '');
        const cleanName = `${nameWithoutExt}_clean.${extension}`;

        // Create download link
        const url = URL.createObjectURL(imageData.cleanBlob);
        const a = document.createElement('a');
        a.style.display = 'none';
        a.href = url;
        a.download = cleanName;

        // Append to body, click, and remove
        document.body.appendChild(a);
        a.click();

        // Clean up
        setTimeout(() => {
            document.body.removeChild(a);
            URL.revokeObjectURL(url);
        }, 100);

        console.log('Download initiated for:', cleanName);
    } catch (error) {
        console.error('Download error:', error);
        alert('Failed to download image. Please try again.');
    }
}

async function processAllImages() {
    const unprocessedImages = images.filter(img => !img.processed);

    for (const imageData of unprocessedImages) {
        await processSingleImage(imageData.id);
        // Small delay for visual effect
        await new Promise(resolve => setTimeout(resolve, 100));
    }
}

async function downloadAllImages() {
    const processedImages = images.filter(img => img.processed);

    if (processedImages.length === 0) {
        alert('No processed images to download');
        return;
    }

    // For single image, just download directly
    if (processedImages.length === 1) {
        downloadImage(processedImages[0].id);
        return;
    }

    // For multiple images, create a ZIP file
    try {
        const zip = new JSZip();
        const folder = zip.folder('cleaned_images');

        // Add all processed images to ZIP
        for (const imageData of processedImages) {
            const extension = imageData.name.split('.').pop();
            const nameWithoutExt = imageData.name.replace(/\.[^/.]+$/, '');
            const cleanName = `${nameWithoutExt}_clean.${extension}`;

            folder.file(cleanName, imageData.cleanBlob);
        }

        // Generate ZIP file
        const zipBlob = await zip.generateAsync({
            type: 'blob',
            compression: 'DEFLATE',
            compressionOptions: { level: 6 }
        });

        // Download ZIP
        const url = URL.createObjectURL(zipBlob);
        const a = document.createElement('a');
        a.style.display = 'none';
        a.href = url;
        a.download = `cleaned_images_${Date.now()}.zip`;

        document.body.appendChild(a);
        a.click();

        setTimeout(() => {
            document.body.removeChild(a);
            URL.revokeObjectURL(url);
        }, 100);

        console.log('ZIP download initiated');
    } catch (error) {
        console.error('ZIP creation error:', error);

        // Fallback: download individually
        alert('ZIP creation failed. Downloading images individually...');
        for (const imageData of processedImages) {
            downloadImage(imageData.id);
            await new Promise(resolve => setTimeout(resolve, 500));
        }
    }
}

function removeImage(imageId) {
    const index = images.findIndex(img => img.id === imageId);
    if (index === -1) return;

    const imageData = images[index];
    if (imageData.processed) {
        processedCount--;
        totalMetadataRemoved -= imageData.metadataCount;
    }

    images.splice(index, 1);

    const card = document.getElementById(imageId);
    if (card) {
        card.style.animation = 'fadeOut 0.3s ease';
        setTimeout(() => {
            card.remove();
            updateUI();
            updateStats();
        }, 300);
    }
}

function clearAll() {
    if (images.length === 0) return;

    if (confirm('Are you sure you want to clear all images?')) {
        images = [];
        processedCount = 0;
        totalMetadataRemoved = 0;
        imagesGrid.innerHTML = '';
        updateUI();
        updateStats();
        fileInput.value = '';
    }
}

function updateUI() {
    if (images.length > 0) {
        imagesSection.style.display = 'block';
        statsSection.style.display = 'block';
    } else {
        imagesSection.style.display = 'none';
        statsSection.style.display = 'none';
        downloadAllBtn.style.display = 'none';
    }
}

function updateStats() {
    totalImagesEl.textContent = images.length;
    processedImagesEl.textContent = processedCount;
    totalMetadataEl.textContent = totalMetadataRemoved;
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

// Add fadeOut animation
const style = document.createElement('style');
style.textContent = `
    @keyframes fadeOut {
        to {
            opacity: 0;
            transform: scale(0.9);
        }
    }
    
    .status-error {
        background: rgba(239, 68, 68, 0.2);
        color: var(--error);
    }
`;
document.head.appendChild(style);
