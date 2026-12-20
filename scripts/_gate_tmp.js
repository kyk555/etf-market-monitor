
const D1 = {"x": ["2021-12", "2022-03", "2022-06", "2022-09", "2022-12", "2023-03", "2023-06", "2023-09", "2023-12", "2024-03", "2024-06", "2024-09", "2024-12", "2025-03", "2025-06", "2025-09", "2025-12", "2026-03", "2026-06", "2026-09"], "ocf": [79.6, 61.8, 65.2, 67.6, 78.5, 66.7, 91.2, 102.9, 99.6, 99.0, 108.5, 115.6, 135.0, 114.2, 128.5, 159.0, 178.8, 150.7, 171.8, 175.5], "capex": [36.6, 35.5, 37.0, 39.3, 39.3, 33.9, 33.4, 36.9, 42.9, 44.3, 52.9, 58.9, 72.3, 71.9, 88.2, 97.3, 118.6, 129.8, 165.1, 201.9], "fcf": [43.0, 26.3, 28.2, 28.3, 39.2, 32.8, 57.8, 65.9, 56.7, 54.7, 55.6, 56.7, 62.7, 42.3, 40.2, 61.7, 60.2, 21.0, 6.7, -26.4]};
const D2 = {"x": ["2021-12", "2022-03", "2022-06", "2022-09", "2022-12", "2023-03", "2023-06", "2023-09", "2023-12", "2024-03", "2024-06", "2024-09", "2024-12", "2025-03", "2025-06", "2025-09", "2025-12", "2026-03", "2026-06", "2026-09"], "ocf_yoy": [-0.1, 6.7, -7.6, -5.4, -1.4, 8.0, 39.9, 52.1, 27.0, 48.3, 18.9, 12.4, 35.5, 15.4, 18.4, 37.6, 32.4, 31.9, 33.7, 10.4], "capex_yoy": [25.6, 29.6, 19.8, 20.1, 7.3, -4.5, -9.7, -6.0, 9.4, 30.5, 58.1, 59.3, 68.5, 62.3, 67.0, 65.3, 64.0, 80.5, 87.0, 107.6], "sci": [-25.6, -22.9, -27.4, -25.5, -8.7, 12.5, 49.5, 58.1, 17.6, 17.8, -39.2, -47.0, -33.0, -47.0, -48.5, -27.7, -31.6, -48.5, -53.3, -97.2]};
const D3 = {"x": ["2021-12", "2022-03", "2022-06", "2022-09", "2022-12", "2023-03", "2023-06", "2023-09", "2023-12", "2024-03", "2024-06", "2024-09", "2024-12", "2025-03", "2025-06", "2025-09", "2025-12", "2026-03", "2026-06", "2026-09"], "series": [{"name": "Microsoft", "color": "#4a9eff", "data": [8.6, 20.0, 17.8, 16.9, 4.9, 17.8, 19.8, 20.7, 9.1, 21.0, 23.3, 19.3, 6.5, 20.3, 25.6, 25.7, 5.9, 15.8, 19.6, 18.6]}, {"name": "Amazon", "color": "#ffb300", "data": [3.2, -17.7, -6.8, -5.0, 12.6, -9.4, 5.0, 8.7, 27.9, 4.1, 7.7, 3.4, 17.8, -8.0, 0.3, 0.4, 14.9, -18.2, -8.8, -34.8]}, {"name": "Alphabet", "color": "#3ecf8e", "data": [18.6, 15.3, 12.6, 16.1, 16.0, 17.2, 21.8, 22.6, 7.9, 16.8, 13.5, 17.6, 24.8, 19.0, 5.3, 24.5, 24.6, 10.1, -5.9, -9.1]}, {"name": "Meta", "color": "#c792ea", "data": [12.7, 8.6, 4.6, 0.3, 5.7, 7.2, 11.2, 13.9, 11.8, 12.8, 11.2, 16.5, 13.6, 11.1, 9.0, 11.2, 14.8, 13.2, 1.7, -1.2]}]};

function draw1(){
  const el = document.getElementById('chart1'); if(!window.echarts) return;
  const c = echarts.init(el);
  c.setOption({
    tooltip: {trigger:'axis'},
    legend: {textStyle:{color:'#9ca3af'}, data:['OCF','Capex','FCF']},
    grid: {left:52, right:20, top:36, bottom:56},
    xAxis: {type:'category', data:D1.x, axisLabel:{color:'#9ca3af', rotate:45}},
    yAxis: {type:'value', name:'$ bn', nameTextStyle:{color:'#9ca3af'}, axisLabel:{color:'#9ca3af'}},
    dataZoom: [{type:'inside'}],
    series: [
      {name:'OCF', type:'bar', data:D1.ocf, itemStyle:{color:'#4a9eff'}},
      {name:'Capex', type:'bar', data:D1.capex, itemStyle:{color:'#ffb300'}},
      {name:'FCF', type:'line', data:D1.fcf, itemStyle:{color:'#3ecf8e'}, lineStyle:{width:2}},
    ],
  });
  window.addEventListener('resize', ()=>c.resize());
}
function draw2(){
  const el = document.getElementById('chart2'); if(!window.echarts) return;
  const c = echarts.init(el);
  c.setOption({
    tooltip: {trigger:'axis'},
    legend: {textStyle:{color:'#9ca3af'}},
    grid: {left:52, right:20, top:36, bottom:56},
    xAxis: {type:'category', data:D2.x, axisLabel:{color:'#9ca3af', rotate:45}},
    yAxis: {type:'value', name:'pp', nameTextStyle:{color:'#9ca3af'}, axisLabel:{color:'#9ca3af'}},
    series: [
      {name:'OCF YoY', type:'line', data:D2.ocf_yoy, itemStyle:{color:'#4a9eff'}},
      {name:'Capex YoY', type:'line', data:D2.capex_yoy, itemStyle:{color:'#ffb300'}},
      {name:'Scissors gap', type:'bar', data:D2.sci, itemStyle:{color:'#c792ea'}},
    ],
  });
  window.addEventListener('resize', ()=>c.resize());
}
function draw3(){
  const el = document.getElementById('chart3'); if(!window.echarts) return;
  const c = echarts.init(el);
  c.setOption({
    tooltip: {trigger:'axis'},
    legend: {textStyle:{color:'#9ca3af'}, data:D3.series.map(s=>s.name)},
    grid: {left:52, right:20, top:36, bottom:56},
    xAxis: {type:'category', data:D3.x, axisLabel:{color:'#9ca3af', rotate:45}},
    yAxis: {type:'value', name:'$ bn', nameTextStyle:{color:'#9ca3af'}, axisLabel:{color:'#9ca3af'}},
    series: D3.series.map(s=>({name:s.name, type:'line', data:s.data, itemStyle:{color:s.color}, lineStyle:{width:2}})),
  });
  window.addEventListener('resize', ()=>c.resize());
}
draw1(); draw2(); draw3();
