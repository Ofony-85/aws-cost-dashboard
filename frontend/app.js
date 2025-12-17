// Your actual API Gateway URL
const API_URL = 'https://4vn60dz92f.execute-api.us-east-1.amazonaws.com/prod/costs';

let costChart = null;

document.addEventListener('DOMContentLoaded', function() {
    loadData();
});

async function loadData() {
    try {
        showLoading();
        
        // Fetch real data from API
        const data = await fetchCostData();
        
        updateStats(data);
        updateChart(data.daily_costs);
        updateServicesList(data.top_services);
        
    } catch (error) {
        console.error('Error loading data:', error);
        showError();
    }
}

async function fetchCostData() {
    const response = await fetch(API_URL);
    
    if (!response.ok) {
        throw new Error('Failed to fetch cost data');
    }
    
    const apiResponse = await response.json();
    
    // Parse the body which contains the actual data
    const bodyData = JSON.parse(apiResponse.body);
    
    // Parse JSON strings from DynamoDB
    return {
        total_cost: parseFloat(bodyData.total_cost),
        daily_avg: parseFloat(bodyData.total_cost) / 30,
        top_services: JSON.parse(bodyData.top_services),
        daily_costs: JSON.parse(bodyData.daily_costs),
        last_updated: bodyData.timestamp
    };
}

function updateStats(data) {
    document.getElementById('total-cost').textContent = `$${data.total_cost.toFixed(2)}`;
    document.getElementById('daily-avg').textContent = `$${data.daily_avg.toFixed(4)}`;
    document.getElementById('top-service').textContent = data.top_services[0].service;
    
    const lastUpdate = new Date(data.last_updated);
    document.getElementById('last-update').textContent = lastUpdate.toLocaleTimeString();
}

function updateChart(dailyCosts) {
    const ctx = document.getElementById('costChart').getContext('2d');
    
    if (costChart) {
        costChart.destroy();
    }
    
    costChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: dailyCosts.map(d => d.date),
            datasets: [{
                label: 'Daily Cost ($)',
                data: dailyCosts.map(d => Math.abs(parseFloat(d.cost))),
                borderColor: '#667eea',
                backgroundColor: 'rgba(102, 126, 234, 0.1)',
                tension: 0.4,
                fill: true
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    display: true,
                    position: 'top'
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        callback: function(value) {
                            return '$' + value.toFixed(4);
                        }
                    }
                }
            }
        }
    });
}

function updateServicesList(services) {
    const container = document.getElementById('services-list');
    container.innerHTML = '';
    
    services.forEach(service => {
        const item = document.createElement('div');
        item.className = 'service-item';
        item.innerHTML = `
            <span class="service-name">${service.service}</span>
            <span class="service-cost">$${service.cost.toFixed(2)}</span>
        `;
        container.appendChild(item);
    });
}

function refreshData() {
    loadData();
}

function showLoading() {
    console.log('Loading data...');
}

function showError() {
    alert('Error loading cost data. Please try again.');
}
