/* Match drill-down for the player statistics tables. */
function createPlayerMatches(rawData, selectPlayer) {
    const globalView = document.getElementById('players-global');
    const detailView = document.getElementById('player-matches');
    const title = document.getElementById('player-matches-title');
    const summary = document.getElementById('player-matches-summary');
    const body = document.getElementById('player-matches-body');
    const fields = { matches: null, titulaire: 'Titulaire', goals: 'Buts', yellow: 'CartonJaune',
        red: 'CartonRouge', minutes: 'Minutes', penalty_marque: 'Penalty_Marque',
        penalty_rate: 'Penalty_Rate', tab_marque: 'TAB_Marque', tab_rate: 'TAB_Rate' };
    const labels = { matches: 'Matchs', titulaire: 'Titularisations', goals: 'Buts', yellow: 'Cartons jaunes',
        red: 'Cartons rouges', minutes: 'Minutes jouées', penalty_marque: 'Pénalties marqués',
        penalty_rate: 'Pénalties ratés', tab_marque: 'TAB marqués en séance', tab_rate: 'TAB ratés en séance' };
    let returnFocus;
    let returnScroll = 0;

    function value(row, metric) {
        if (metric === 'matches') return 1;
        if (metric === 'titulaire') return String(row.Titulaire || '').startsWith('Tit') ? 1 : 0;
        return Number(row[fields[metric]]) || 0;
    }

    function open(player, season, metric, button) {
        const filters = ['Saison', 'Competition', 'Equipe', 'Lieu'].map(field =>
            [field, document.getElementById('filter' + field).value]);
        const rows = rawData.filter(row => row.Joueur === player && (!season || row.Saison === season)
            && filters.every(([field, selected]) => !selected || row[field] === selected)
            && value(row, metric) > 0).sort((a, b) => String(b.Date).localeCompare(String(a.Date)));
        title.textContent = `${player} — ${labels[metric]}${season ? ' — ' + season : ''}`;
        const total = rows.reduce((sum, row) => sum + value(row, metric), 0);
        const context = filters.filter(([, selected]) => selected).map(([, selected]) => selected);
        summary.textContent = `${rows.length} match(s) · Total : ${total} ${labels[metric].toLowerCase()}`
            + (context.length ? ' · Filtres : ' + context.join(' / ') : '');
        body.replaceChildren();
        rows.forEach(row => {
            const tr = document.createElement('tr');
            const values = [row.Date, row.Saison, row.Competition, row.Equipe, row.Lieu, row.Titulaire,
                row.Minutes, row.Buts, row.CartonJaune, row.CartonRouge,
                `${row.Penalty_Marque || 0} / ${row.Penalty_Rate || 0}`,
                `${row.TAB_Marque || 0} / ${row.TAB_Rate || 0}`];
            values.forEach(text => {
                const td = document.createElement('td');
                td.textContent = text;
                tr.appendChild(td);
            });
            const td = document.createElement('td');
            const link = document.createElement('a');
            link.href = '/formation/' + encodeURIComponent(row.match_key);
            link.textContent = 'Feuille du match';
            link.target = '_blank';
            link.rel = 'noopener';
            link.setAttribute('aria-label', `Feuille du match contre ${row.Equipe} du ${row.Date} (nouvel onglet)`);
            td.appendChild(link);
            tr.appendChild(td);
            body.appendChild(tr);
        });
        if (!rows.length) {
            const td = document.createElement('td');
            td.colSpan = 13;
            td.textContent = 'Aucun match enregistré pour cette statistique avec les filtres actuels.';
            const tr = document.createElement('tr');
            tr.appendChild(td);
            body.appendChild(tr);
        }
        returnFocus = button;
        returnScroll = window.scrollY;
        globalView.hidden = true;
        detailView.hidden = false;
        title.focus();
        detailView.scrollIntoView({block: 'start'});
    }

    document.querySelectorAll('[data-back-players]').forEach(button => button.addEventListener('click', () => {
        detailView.hidden = true;
        globalView.hidden = false;
        if (returnFocus && returnFocus.isConnected) returnFocus.focus({preventScroll: true});
        window.scrollTo({top: returnScroll});
    }));

    function button(cell, text, player, season, metric) {
        const element = document.createElement('button');
        element.type = 'button';
        element.className = 'stat-link';
        element.textContent = text;
        element.setAttribute('aria-label', `${player} : ${labels[metric]}${season ? ' en ' + season : ''}, afficher les matchs`);
        element.addEventListener('click', () => open(player, season, metric, element));
        cell.appendChild(element);
    }

    function decorateRow(tr, player, season, metrics, stats) {
        tr.removeAttribute('onclick');
        metrics.forEach((metric, index) => {
            const cell = tr.cells[index];
            const text = cell.textContent.trim() || '0';
            cell.replaceChildren();
            if (metric === 'player') {
                const element = document.createElement('button');
                element.type = 'button';
                element.className = 'stat-link';
                element.textContent = player;
                element.addEventListener('click', () => selectPlayer(player));
                cell.appendChild(element);
            } else if (metric === 'penalty' || metric === 'tab') {
                const prefix = metric === 'penalty' ? 'penalty' : 'tab';
                button(cell, `${stats[prefix + '_marque']} marqués`, player, season, prefix + '_marque');
                cell.appendChild(document.createTextNode(' / '));
                button(cell, `${stats[prefix + '_rate']} ratés`, player, season, prefix + '_rate');
            } else {
                button(cell, text, player, season, metric);
            }
        });
    }

    return function decorate(playerStats, seasonalBreakdown) {
        ['buteurs-body', 'capes-body', 'details-body'].forEach(id => {
            document.querySelectorAll('#' + id + ' tr').forEach(tr => {
                if (tr.cells.length < 2) return;
                const player = tr.cells[0].textContent.trim();
                const metrics = id === 'details-body'
                    ? ['player', 'matches', 'titulaire', 'goals', 'yellow', 'red', 'minutes', 'penalty', 'tab']
                    : ['player', id === 'buteurs-body' ? 'goals' : 'matches'];
                decorateRow(tr, player, '', metrics, playerStats[player]);
            });
        });
        const players = Object.keys(playerStats);
        // A season must always refer to one player, never an ambiguous text search.
        if (players.length !== 1) return;
        const metrics = ['matches', 'matches', 'goals', 'yellow', 'red', 'minutes', 'penalty', 'tab'];
        document.querySelectorAll('#seasonal-body tr').forEach(tr => {
            const season = tr.cells[0].textContent.trim();
            decorateRow(tr, players[0], season, metrics, seasonalBreakdown[season]);
        });
        document.querySelectorAll('#seasonal-foot tr').forEach(tr =>
            decorateRow(tr, players[0], '', metrics, playerStats[players[0]]));
    };
}
