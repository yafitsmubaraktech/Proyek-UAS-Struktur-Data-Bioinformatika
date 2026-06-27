document.addEventListener('DOMContentLoaded', () => {
    // DOM Elements
    const dropZone = document.getElementById('dropZone');
    const fileInput = document.getElementById('fileInput');
    const fileInfo = document.getElementById('fileInfo');
    const analysisResult = document.getElementById('analysisResult');
    const downloadCsvBtn = document.getElementById('downloadCsvBtn');

    // Chart Global Variables mencegah duplikasi instance kanvas
    let dotChartInstance = null;
    let pieChartInstance = null;

    // Parsed Global Result Dataset Container
    let sequenceDataArray = [];

    // Daftarkan ChartJS DataLabels Plugin secara global untuk Pie Chart
    Chart.register(ChartDataLabels);

    // Trigger Click Upload
    dropZone.addEventListener('click', () => fileInput.click());

    // Drag and Drop Effects Handles
    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.classList.add('drag-over');
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, () => dropZone.classList.remove('drag-over'));
    });

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        if (e.dataTransfer.files.length > 0) {
            processFile(e.dataTransfer.files[0]);
        }
    });

    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            processFile(e.target.files[0]);
        }
    });

    // File processor router
    function processFile(file) {
        fileInfo.textContent = `${file.name} (${(file.size/1024).toFixed(2)} KB)`;
        
        const reader = new FileReader();
        const extension = file.name.split('.').pop().toLowerCase();

        reader.onload = function(e) {
            const content = e.target.result;
            if (extension === 'fastq' || extension === 'fq') {
                parseFASTQ(content);
            } else {
                parseFASTA(content);
            }
            calculateMetricsAndRender();
        };
        reader.readAsText(file);
    }

    // Parser FASTA
    function parseFASTA(text) {
        sequenceDataArray = [];
        const lines = text.split(/\r?\n/);
        let currentSeq = null;

        for (let line of lines) {
            line = line.trim();
            if (line.startsWith('>')) {
                if (currentSeq) sequenceDataArray.push(currentSeq);
                currentSeq = {
                    name: line.substring(1),
                    sequence: ''
                };
            } else if (line && currentSeq) {
                currentSeq.sequence += line.toUpperCase();
            }
        }
        if (currentSeq) sequenceDataArray.push(currentSeq);
    }

    // Parser FASTQ 
    function parseFASTQ(text) {
        sequenceDataArray = [];
        const lines = text.split(/\r?\n/);
        
        for (let i = 0; i < lines.length; i += 4) {
            if (lines[i] && lines[i].startsWith('@')) {
                const name = lines[i].substring(1).trim();
                const sequence = lines[i+1] ? lines[i+1].trim().toUpperCase() : '';
                if (name && sequence) {
                    sequenceDataArray.push({ name, sequence });
                }
            }
        }
    }

    // Core Analysis Engine
    function calculateMetricsAndRender() {
        if (sequenceDataArray.length === 0) {
            alert('Gagal mendeteksi sequence valid dari file yang dimasukkan.');
            return;
        }

        let totalLength = 0;
        let globalA = 0, globalT = 0, globalG = 0, globalC = 0, globalN = 0;
        let globalGCSkewSum = 0;
        let globalATSkewSum = 0;
        
        let longestSeq = sequenceDataArray[0];
        let shortestSeq = sequenceDataArray[0];

        sequenceDataArray.forEach(seq => {
            const seqLen = seq.sequence.length;
            totalLength += seqLen;

            if (seqLen > longestSeq.sequence.length) longestSeq = seq;
            if (seqLen < shortestSeq.sequence.length) shortestSeq = seq;

            let countA = 0, countT = 0, countG = 0, countC = 0, countN = 0;
            for (let char of seq.sequence) {
                if (char === 'A') countA++;
                else if (char === 'T') countT++;
                else if (char === 'G') countG++;
                else if (char === 'C') countC++;
                else countN++;
            }

            seq.len = seqLen;
            seq.A = countA; seq.T = countT; seq.G = countG; seq.C = countC; seq.N = countN;
            
            const gcCount = countG + countC;
            const atCount = countA + countT;
            
            seq.gcPct = seqLen > 0 ? (gcCount / seqLen) * 100 : 0;
            seq.atPct = seqLen > 0 ? (atCount / seqLen) * 100 : 0;

            seq.gcSkew = (countG + countC) > 0 ? (countG - countC) / (countG + countC) : 0;
            seq.atSkew = (countA + countT) > 0 ? (countA - countT) / (countA + countT) : 0;

            globalA += countA; globalT += countT; globalG += countG; globalC += countC; globalN += countN;
            globalGCSkewSum += seq.gcSkew;
            globalATSkewSum += seq.atSkew;
        });

        const totalGC = globalG + globalC;
        const totalAT = globalA + globalT;
        const globalGCPct = totalLength > 0 ? (totalGC / totalLength) * 100 : 0;
        const globalATPct = totalLength > 0 ? (totalAT / totalLength) * 100 : 0;
        const avgLength = totalLength / sequenceDataArray.length;

        // Injeksi metrik utama ke DOM
        document.getElementById('mTotalSeq').textContent = sequenceDataArray.length.toLocaleString('id-ID');
        document.getElementById('mTotalLength').textContent = totalLength.toLocaleString('id-ID');
        document.getElementById('mGCContent').textContent = globalGCPct.toFixed(2) + '%';
        document.getElementById('mATContent').textContent = globalATPct.toFixed(2) + '%';

        // Update Tabel UI
        document.getElementById('countA').textContent = globalA.toLocaleString('id-ID');
        document.getElementById('pctA').textContent = totalLength > 0 ? ((globalA/totalLength)*100).toFixed(2) + '%' : '0%';
        document.getElementById('countT').textContent = globalT.toLocaleString('id-ID');
        document.getElementById('pctT').textContent = totalLength > 0 ? ((globalT/totalLength)*100).toFixed(2) + '%' : '0%';
        document.getElementById('countG').textContent = globalG.toLocaleString('id-ID');
        document.getElementById('pctG').textContent = totalLength > 0 ? ((globalG/totalLength)*100).toFixed(2) + '%' : '0%';
        document.getElementById('countC').textContent = globalC.toLocaleString('id-ID');
        document.getElementById('pctC').textContent = totalLength > 0 ? ((globalC/totalLength)*100).toFixed(2) + '%' : '0%';

        // Pengolahan data Top 3 GC
        const sortedGC = [...sequenceDataArray].sort((a, b) => b.gcPct - a.gcPct);
        const top3Container = document.getElementById('top3List');
        top3Container.innerHTML = '';
        
        const medals = ['🥇', '🥈', '🥉'];
        for (let i = 0; i < Math.min(3, sortedGC.length); i++) {
            const entry = sortedGC[i];
            const div = document.createElement('div');
            div.className = `top3-item rank-${i+1}`;
            div.innerHTML = `
                <span class="rank-badge">${medals[i]}</span>
                <div class="top3-meta">
                    <div class="top3-name" title="${entry.name}">${entry.name}</div>
                    <div class="top3-len">${entry.len.toLocaleString('id-ID')} bp</div>
                </div>
                <div class="top3-val">${entry.gcPct.toFixed(1)}% GC</div>
            `;
            top3Container.appendChild(div);
        }

        // Update Metrik Tambahan
        document.getElementById('statGCSkew').textContent = (globalGCSkewSum / sequenceDataArray.length).toFixed(4);
        document.getElementById('statATSkew').textContent = (globalATSkewSum / sequenceDataArray.length).toFixed(4);
        document.getElementById('statLongest').textContent = `${longestSeq.name.split(' ')[0]} (${longestSeq.len} bp)`;
        document.getElementById('statShortest').textContent = `${shortestSeq.name.split(' ')[0]} (${shortestSeq.len} bp)`;
        document.getElementById('statAvgLength').textContent = Math.round(avgLength).toLocaleString('id-ID') + ' bp';
        document.getElementById('statUnknownN').textContent = globalN.toLocaleString('id-ID');

        // Render visualisasi grafik baru
        renderNewVisualizations(globalA, globalT, globalG, globalC);

        analysisResult.classList.remove('hidden');
        analysisResult.scrollIntoView({ behavior: 'smooth' });
    }

    function renderNewVisualizations(gA, gT, gG, gC) {
        if (dotChartInstance) dotChartInstance.destroy();
        if (pieChartInstance) pieChartInstance.destroy();

        Chart.defaults.color = '#E0AAFF';
        Chart.defaults.font.family = "'Poppins', sans-serif";

        // --- PEMBARUAN LOGIKA: SCATTER/DOT PLOT READING FRAME ATG ---
        const sampleSeq = sequenceDataArray[0].sequence;
        const seqLen = sampleSeq.length;
        
        const chartDataPoints = [];

        // Lakukan pemindaian indeks triplet basa untuk menemukan ATG
        for (let i = 0; i <= seqLen - 3; i++) {
            const triplet = sampleSeq.substring(i, i + 3);
            if (triplet === 'ATG') {
                // Sumbu X: Koordinat posisi basa (1-based index)
                // Sumbu Y: Reading Frame matematis (1, 2, atau 3) berdasarkan sisa bagi indeks ke-i
                const readingFrame = (i % 3) + 1;
                chartDataPoints.push({ x: i + 1, y: readingFrame });
            }
        }

        // 1. Inisialisasi Grafik Dot Plot (Scatter Chart)
        const ctxDot = document.getElementById('atgDotPlot').getContext('2d');
        dotChartInstance = new Chart(ctxDot, {
            type: 'scatter', // Menggunakan tipe scatter untuk dot plot koordinat X dan Y numerik
            data: {
                datasets: [{
                    label: 'Start Codon (ATG)',
                    data: chartDataPoints,
                    backgroundColor: '#C77DFF',
                    borderColor: '#9D4EDD',
                    borderWidth: 1,
                    pointRadius: 5,
                    pointHoverRadius: 7,
                    pointStyle: 'circle' // Berbentuk titik bulat sesuai permintaan
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    datalabels: { display: false }, // Sembunyikan label teks angka di dalam plot
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                return `ATG di posisi: ${context.parsed.x} bp (Reading Frame ${context.parsed.y})`;
                            }
                        }
                    }
                },
                scales: {
                    x: {
                        type: 'linear',
                        title: { display: true, text: 'Posisi Genom Secara Keseluruhan (bp)', color: '#E0AAFF' },
                        min: 1,
                        max: seqLen || 100,
                        grid: { color: 'rgba(255,255,255,0.03)' },
                        ticks: { stepSize: Math.ceil(seqLen / 10) }
                    },
                    y: {
                        type: 'linear',
                        title: { display: true, text: 'Reading Frame', color: '#E0AAFF' },
                        min: 0.5,
                        max: 3.5,
                        grid: { color: 'rgba(255,255,255,0.05)' },
                        ticks: {
                            stepSize: 1,
                            callback: function(value) {
                                if ([1, 2, 3].includes(value)) {
                                    return 'RF ' + value; // Label sumbu Y berupa RF 1, RF 2, atau RF 3
                                }
                                return '';
                            }
                        }
                    }
                }
            }
        });

        // 2. Inisialisasi Pie Chart Komposisi ATGC Global Ber-angka
        const totalBases = gA + gT + gG + gC;
        const ctxPie = document.getElementById('atgcPieChart').getContext('2d');
        
        pieChartInstance = new Chart(ctxPie, {
            type: 'pie',
            data: {
                labels: ['Adenin (A)', 'Timin (T)', 'Guanin (G)', 'Sitosin (C)'],
                datasets: [{
                    data: [gA, gT, gG, gC],
                    backgroundColor: [
                        '#C77DFF', // A
                        '#9D4EDD', // T
                        '#5A189A', // G
                        '#240046'  // C
                    ],
                    borderColor: 'rgba(255, 255, 255, 0.2)',
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'right',
                        labels: { boxWidth: 12, padding: 10 }
                    },
                    datalabels: {
                        display: true,
                        color: '#FFFFFF',
                        font: { weight: 'bold', size: 11 },
                        formatter: (value) => {
                            if (totalBases === 0) return '0%';
                            return ((value / totalBases) * 100).toFixed(1) + '%';
                        },
                        textShadowColor: 'rgba(0, 0, 0, 0.8)',
                        textShadowBlur: 4
                    }
                }
            }
        });
    }

    // Export CSV Engine
    downloadCsvBtn.addEventListener('click', () => {
        if (sequenceDataArray.length === 0) return;

        let csvContent = "data:text/csv;charset=utf-8,";
        csvContent += "Sequence Name,Length,GC Content (%),AT Content (%),A,T,G,C,GC Skew,AT Skew\n";

        sequenceDataArray.forEach(s => {
            const cleanName = s.name.replace(/,/g, ' ');
            const row = [
                `"${cleanName}"`, s.len, s.gcPct.toFixed(4), s.atPct.toFixed(4),
                s.A, s.T, s.G, s.C, s.gcSkew.toFixed(4), s.atSkew.toFixed(4)
            ].join(",");
            csvContent += row + "\n";
        });

        const encodedUri = encodeURI(csvContent);
        const link = document.createElement("a");
        link.setAttribute("href", encodedUri);
        link.setAttribute("download", "nanonucleid_analyzer_report.csv");
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
    });
});