
document.addEventListener('DOMContentLoaded', function () {
    // 1. Market Analytics Chart - REMOVED

    // 2. Price History Chart (Product Analysis)
    const historyCtx = document.getElementById('priceHistoryChart');
    if (historyCtx) {
        const currentPrice = parseFloat(historyCtx.dataset.currentPrice);
        // Mock historical data based on current price
        const historyData = [
            currentPrice * 0.9,
            currentPrice * 0.95,
            currentPrice * 0.92,
            currentPrice * 0.98,
            currentPrice * 1.02,
            currentPrice
        ];
        const labels = ['5 Weeks Ago', '4 Weeks Ago', '3 Weeks Ago', '2 Weeks Ago', 'Last Week', 'Today'];

        new Chart(historyCtx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Price Trend',
                    data: historyData,
                    borderColor: 'rgb(75, 192, 192)',
                    tension: 0.1,
                    fill: false
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    title: { display: true, text: 'Price fluctuation over last 5 weeks' }
                }
            }
        });
    }

    // 3. Demand Analysis Chart (Product Analysis)
    const demandCtx = document.getElementById('demandChart');
    if (demandCtx) {
        const rating = parseFloat(demandCtx.dataset.rating);
        // Heuristic: Higher rating = Higher demand share
        const positiveSentiment = (rating / 5) * 100;
        const negativeSentiment = 100 - positiveSentiment;

        new Chart(demandCtx, {
            type: 'doughnut',
            data: {
                labels: ['Positive Sentiment (Demand)', 'Negative Sentiment (Risk)'],
                datasets: [{
                    data: [positiveSentiment, negativeSentiment],
                    backgroundColor: [
                        'rgba(75, 192, 192, 0.6)',
                        'rgba(255, 99, 132, 0.6)'
                    ],
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    title: { display: true, text: 'Demand Sentiment Analysis' }
                }
            }
        });
    }

    // 4. Prediction Chart (Predict Page)
    const predictCtx = document.getElementById('predictionChart');
    if (predictCtx) {
        const initial = parseFloat(predictCtx.dataset.initial);
        const final = parseFloat(predictCtx.dataset.final);

        new Chart(predictCtx, {
            type: 'bar',
            data: {
                labels: ['Base Price', 'Recommended Price'],
                datasets: [{
                    label: 'Price Comparison',
                    data: [initial, final],
                    backgroundColor: [
                        'rgba(201, 203, 207, 0.6)', // Grey for base
                        final > initial ? 'rgba(75, 192, 192, 0.6)' : 'rgba(255, 99, 132, 0.6)' // Green if up, Red if down
                    ],
                    borderColor: [
                        'rgb(201, 203, 207)',
                        final > initial ? 'rgb(75, 192, 192)' : 'rgb(255, 99, 132)'
                    ],
                    borderWidth: 1
                }]
            },
            options: {
                indexAxis: 'y', // Horizontal bar
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false },
                    title: { display: true, text: 'Price Adjustment Visualization' }
                }
            }
        });
    }
});
