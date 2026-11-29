(() => {
  const get = id => document.getElementById(id);
  const {summaries, teams, sports, baseline, team_names} = JSON.parse(get('mix-data').textContent);
  const year = get('mix-year'), mode = get('mix-mode'), sport = get('mix-sport');
  const teamName = code => team_names[code] || code;
  const percent = n => (n * 100).toFixed(2) + '%';
  const signed = n => (n > 0 ? '+' : '') + n.toFixed(2);
  const ceiling = Math.ceil(Math.max(...teams.map(row => row[3]))*20)/20;
  get('mix-rank-scale').textContent = `份额刻度 0–${Math.round(ceiling * 100)}%，各届与各口径共用。`;
  let animation;
  function tableRow(label, values) {
    const row = document.createElement('tr');
    const heading = document.createElement('th');
    heading.scope = 'row';
    heading.textContent = label;
    row.append(heading);
    for (const value of values) row.insertCell().textContent = value;
    return row;
  }
  function render() {
    const selectedYear = Number(year.value);
    const selectedMode = mode.value;
    const summary = summaries.find(row => row[0] === selectedYear && row[1] === selectedMode);
    const roster = teams.filter(row => row[0] === selectedYear && row[1] === selectedMode);
    const prior = summaries.find(row => row[0] === 2016 && row[1] === selectedMode);
    get('mix-share').textContent = percent(summary[6]);
    get('mix-effective').textContent = summary[7].toFixed(2);
    get('mix-delta').textContent = signed(100 * (summary[6] - prior[6])) + ' 个百分点';
    const cohort = roster.reduce((sum,row) => sum + (baseline.includes(row[2]) ? row[3] : 0),0);
    get('mix-cohort').textContent = `固定 2016 年标准化榜五队（${baseline.map(teamName).join('、')}）的合计份额为 ${percent(cohort)}。`;
    get('mix-ranks').replaceChildren(...roster.slice(0,5).map(([, ,code,share],index) => {
      const row = document.createElement('li');
      for (const [className,label] of [
        ['mix-rank-number',String(index+1)],
        ['mix-team-name',teamName(code)],
        ['mix-rank-bar',''],
        ['mix-rank-value',percent(share)],
      ]) {
        const text = document.createElement('span');
        text.className = className;
        text.textContent = label;
        if (className === 'mix-rank-bar') {
          text.setAttribute('aria-hidden','true');
          text.style.setProperty('--mix-width', share / ceiling * 100 + '%');
        } else if (className === 'mix-rank-number') {
          text.setAttribute('aria-hidden','true');
        }
        row.append(text);
      }
      return row;
    }));
    get('mix-methods').replaceChildren(...summaries.filter(row => row[0] === selectedYear).map(row => {
      const reference = summaries.find(item => item[0] === 2016 && item[1] === row[1]);
      const line = tableRow(row[1], [percent(row[6]), signed(100*(row[6]-reference[6])), row[7].toFixed(2)]);
      line.classList.toggle('mix-selected-method', row[1] === selectedMode);
      return line;
    }));
    const current = roster.slice(0,5).map(row => row[2]);
    const previousShares = new Map(teams.filter(row => row[0] === 2016 && row[1] === selectedMode).map(row => [row[2],row[3]]));
    const currentShares = new Map(roster.map(row => [row[2],row[3]]));
    get('mix-current-year').textContent = selectedYear + ' 份额';
    get('mix-members').replaceChildren(...[...new Set([...current,...baseline])].map(code => {
      const before = previousShares.get(code) || 0;
      const after = currentShares.get(code) || 0;
      const status = current.includes(code) ? (baseline.includes(code) ? '留在前五' : '进入前五') : '离开前五';
      return tableRow(teamName(code) + '（' + code + '）', [status,percent(before),percent(after),signed(100*(after-before))]);
    }));
    if (!matchMedia('(prefers-reduced-motion: reduce)').matches && get('mix-result').animate) {
      animation?.cancel();
      animation = get('mix-result').animate([{opacity:.62},{opacity:1}], {duration:190,easing:'ease-out'});
    }
  }
  function showSport() {
    const entry = sports.find(row => row[0] === sport.value);
    const [, name, weight, contribution, counts] = entry;
    get('mix-sport-result').textContent = `${name}的固定权重为 ${percent(weight)}。2016／2020／2024 获奖记录分别为 ${counts.join('／')} 条。该运动对固定五队 2016→2024 份额变化的贡献为 ${signed(contribution)} 个百分点。`;
    for (const button of get('mix-sport-examples').children) {
      button.setAttribute('aria-pressed',String(button.dataset.sport === sport.value));
    }
  }
  sport.replaceChildren(...sports.map(([key,name]) => new Option(name,key)));
  for (const key of ['Athletics','Fencing','Gymnastics']) {
    const entry = sports.find(row => row[0] === key);
    if (!entry) continue;
    const button = document.createElement('button');
    button.type = 'button';
    button.dataset.sport = key;
    button.textContent = entry[1];
    button.addEventListener('click', () => { sport.value = key; showSport(); });
    get('mix-sport-examples').append(button);
  }
  for (const select of [year,mode]) select.addEventListener('change',render);
  sport.addEventListener('change',showSport);
  render();
  showSport();
})();
