import React, { useEffect, useRef, useState } from 'react';
import { createRoot } from 'react-dom/client';
import * as echarts from 'echarts';
import './style.css';
type Club = {
    id: number;
    name: string;
    slug: string;
};
type Employee = {
    id: number;
    club_id: number;
    name: string;
    position: string;
};
type Criterion = {
    id: number;
    name: string;
    weight: number;
};
type Metric = {
    csat: number | null;
    nps: number | null;
    average: number | null;
    count: number;
};
type Report = {
    metrics: Metric & {
        competence: number | null;
        employees: number;
        assessed: number;
    };
    ranking: {
        id: number;
        rank: number;
        name: string;
        position: string;
        club: string;
        score: number;
    }[];
    clubs: (Metric & {
        name: string;
    })[];
    trend: {
        date: string;
        average: number;
        count: number;
    }[];
    feedback: {
        id: number;
        rating: number;
        recommendation: number;
        comment: string;
        club: string;
        created_at: string;
    }[];
    assessments: {
        id: number;
        employee: string;
        score: number;
        created_at: string;
    }[];
};
const fmt = (n: number | null | undefined, s = '') => n == null ? '—' : `${n.toLocaleString('ru-RU')}${s}`;
async function request<T>(path: string, token = '', body?: unknown): Promise<T> { const res = await fetch('/api' + path, { method: body === undefined ? 'GET' : 'POST', headers: { 'Content-Type': 'application/json', ...(token ? { Authorization: `Bearer ${token}` } : {}) }, body: body === undefined ? undefined : JSON.stringify(body) }); if (!res.ok) {
    const e = await res.json().catch(() => ({}));
    throw new Error(typeof e.detail === 'string' ? e.detail : `Ошибка ${res.status}`);
} return res.json() as Promise<T>; }
function Chart({ option }: {
    option: echarts.EChartsOption;
}) { const ref = useRef<HTMLDivElement>(null); useEffect(() => { if (!ref.current)
    return; const chart = echarts.init(ref.current); chart.setOption(option); const obs = new ResizeObserver(() => chart.resize()); obs.observe(ref.current); return () => { obs.disconnect(); chart.dispose(); }; }, [option]); return <div ref={ref} className="chart"/>; }
function Survey({ slug }: {
    slug: string;
}) { const [name, setName] = useState(''), [rating, R] = useState(5), [nps, N] = useState(10), [comment, C] = useState(''), [done, D] = useState(false), [error, E] = useState(''); useEffect(() => { request<{
    name: string;
}>(`/public/clubs/${encodeURIComponent(slug)}`).then(x => setName(x.name)).catch(e => E(e.message)); }, [slug]); return <main className="auth"><div className="panel form"><div className="brand">Sport<span>Hub</span> / 02</div><h1>{done ? 'Спасибо за отзыв!' : 'Как прошел ваш визит?'}</h1><p>{name}</p>{!done && <form onSubmit={async (e) => { e.preventDefault(); try {
    E('');
    await request(`/public/clubs/${encodeURIComponent(slug)}/feedback`, '', { rating, recommendation: nps, comment });
    D(true);
}
catch (e) {
    E(String(e));
} }}><label>Оценка обслуживания (1–5)</label><div className="choices">{[1, 2, 3, 4, 5].map(v => <button type="button" key={v} className={rating === v ? 'active' : ''} onClick={() => R(v)}>{v}</button>)}</div><label>Вероятность рекомендации (0–10)</label><div className="choices wrap">{Array.from({ length: 11 }, (_, i) => <button type="button" key={i} className={nps === i ? 'active' : ''} onClick={() => N(i)}>{i}</button>)}</div><label>Комментарий (необязательно, без персональных данных)</label><textarea value={comment} maxLength={1000} onChange={e => C(e.target.value)}/><button className="primary" disabled={!name}>Отправить отзыв</button></form>}{error && <p role="alert" className="error">{error}</p>}</div></main>; }
function App() {
    const [token, T] = useState(sessionStorage.getItem('token') || ''), [role, Role] = useState(sessionStorage.getItem('role') || ''), [login, L] = useState('admin'), [password, P] = useState(''), [err, E] = useState(''), [page, Page] = useState('Обзор'), [clubs, Clubs] = useState<Club[]>([]), [employees, Employees] = useState<Employee[]>([]), [criteria, Criteria] = useState<Criterion[]>([]), [report, Report] = useState<Report | null>(null), [club, ClubId] = useState(''), [start, Start] = useState(''), [end, End] = useState(''), [emp, Emp] = useState(''), [answers, Answers] = useState<Record<number, number>>({}), [name, Name] = useState(''), [position, Position] = useState(''), [newClub, NewClub] = useState(''), [notice, Notice] = useState('');
    const query = new URLSearchParams();
    if (club)
        query.set('club_id', club);
    if (start)
        query.set('start', start);
    if (end)
        query.set('end', end);
    const q = query.toString();
    const load = async () => { try {
        E('');
        const [c, es, cr, r] = await Promise.all([request<Club[]>('/clubs', token), request<Employee[]>(`/employees?${club ? 'club_id=' + club : ''}`, token), request<Criterion[]>('/criteria', token), request<Report>('/dashboard?' + q, token)]);
        Clubs(c);
        Employees(es);
        Criteria(cr);
        Report(r);
    }
    catch (e) {
        E(String(e));
        Report(null);
    } };
    useEffect(() => { if (token)
        void load(); }, [token, q]);
    const logout = () => { sessionStorage.clear(); T(''); Role(''); Report(null); ClubId(''); E(''); Notice(''); };
    if (!token)
        return <main className="auth"><div className="panel form"><div className="brand">Sport<span>Hub</span> / 02</div><p className="eyebrow">QUALITY INTELLIGENCE</p><h1>Управляйте качеством сервиса.</h1><p>Войдите в рабочее пространство спортивного клуба.</p><form onSubmit={async (e) => { e.preventDefault(); try {
            E('');
            const r = await request<{
                access_token: string;
                role: string;
            }>('/login', '', { username: login, password });
            sessionStorage.setItem('token', r.access_token);
            sessionStorage.setItem('role', r.role);
            T(r.access_token);
            Role(r.role);
            P('');
        }
        catch (e) {
            E(String(e));
        } }}><label>Логин</label><input value={login} onChange={e => L(e.target.value)} required/><label>Пароль</label><input type="password" value={password} onChange={e => P(e.target.value)} required/><button className="primary">Войти в систему</button></form>{err && <p role="alert" className="error">{err}</p>}</div></main>;
    const m = report?.metrics;
    const write = role === 'admin' || role === 'manager';
    const nav = ['Обзор', 'Сотрудники', 'Оценка компетенций', 'Отзывы', 'Опрос клиентов'];
    return <div className="layout"><aside><div className="brand">Sport<span>Hub</span><small> / 02</small></div><p className="eyebrow">РАБОЧЕЕ ПРОСТРАНСТВО</p>{nav.map((p, i) => <button key={p} className={page === p ? 'nav active' : 'nav'} onClick={() => { Page(p); Notice(''); }}><span>{['◈', '◎', '✦', '◉', '↗'][i]}</span>{p}</button>)}<div className="side-bottom"><p>Роль: {role}</p><button onClick={logout}>Выйти</button></div></aside><main><header><div><p className="eyebrow">SPORT CLUB MANAGEMENT</p><h1>{page}</h1></div><button onClick={async () => { try {
        const r = await fetch('/api/export?' + q, { headers: { Authorization: `Bearer ${token}` } });
        if (!r.ok)
            throw Error('Ошибка экспорта');
        const url = URL.createObjectURL(await r.blob());
        const a = document.createElement('a');
        a.href = url;
        a.download = 'sporthub-ranking.csv';
        a.click();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
    }
    catch (e) {
        E(String(e));
    } }}>↓ Экспорт CSV</button></header><div className="filters"><select aria-label="Филиал" value={club} onChange={e => { ClubId(e.target.value); Emp(''); }}><option value="">Все доступные филиалы</option>{clubs.map(c => <option key={c.id} value={c.id}>{c.name}</option>)}</select><label>С <input type="date" value={start} onChange={e => Start(e.target.value)}/></label><label>По <input type="date" value={end} onChange={e => End(e.target.value)}/></label><button onClick={() => { Start(''); End(''); ClubId(''); }}>Сбросить</button></div>{err && <p role="alert" className="error">{err}</p>}{notice && <p className="notice">{notice}</p>}
    {page === 'Обзор' && <><div className="kpis">{[['CSAT', fmt(m?.csat, '%'), 'Доля оценок 4–5'], ['NPS', fmt(m?.nps), 'Индекс рекомендаций'], ['Компетентность', fmt(m?.competence, '%'), 'Последние оценки'], ['Отзывы', fmt(m?.count), 'За выбранный период']].map(([a, b, c]) => <div className="panel kpi" key={a}><p>{a}</p><strong>{b}</strong><small>{c}</small></div>)}</div><div className="charts"><section className="panel"><h2>Динамика обслуживания</h2><Chart option={{ tooltip: { trigger: 'axis' }, grid: { left: 45, right: 20, top: 25, bottom: 40 }, xAxis: { type: 'category', data: report?.trend.map(x => x.date.slice(5)) || [] }, yAxis: { type: 'value', min: 0, max: 5 }, series: [{ type: 'line', smooth: true, data: report?.trend.map(x => x.average) || [], itemStyle: { color: '#0d9b85' }, areaStyle: { opacity: .1 } }] }}/></section><section className="panel"><h2>CSAT по филиалам</h2><Chart option={{ tooltip: {}, grid: { left: 45, right: 20, top: 25, bottom: 50 }, xAxis: { type: 'category', data: report?.clubs.map(x => x.name) || [], axisLabel: { interval: 0 } }, yAxis: { min: 0, max: 100 }, series: [{ type: 'bar', data: report?.clubs.map(x => x.csat) || [], itemStyle: { color: '#0d9b85', borderRadius: [5, 5, 0, 0] } }] }}/></section></div><section className="panel"><h2>Рейтинг сотрудников</h2><p>Оценено {m?.assessed ?? 0} из {m?.employees ?? 0}</p><div className="scroll"><table><thead><tr><th>Место</th><th>Сотрудник</th><th>Филиал</th><th>Индекс</th></tr></thead><tbody>{report?.ranking.map(x => <tr key={x.id}><td>{x.rank}</td><td>{x.name}<small>{x.position}</small></td><td>{x.club}</td><td><div className="score"><div style={{ width: x.score + '%' }}/></div>{fmt(x.score, '%')}</td></tr>)}</tbody></table></div></section></>}{page === 'Сотрудники' && <section className="panel"><h2>Справочник сотрудников</h2>{write && <form className="inlineform" onSubmit={async (e) => { e.preventDefault(); try {
        await request('/employees', token, { club_id: Number(newClub || club || clubs[0]?.id), name, position });
        Name('');
        Position('');
        Notice('Сотрудник добавлен');
        await load();
    }
    catch (e) {
        E(String(e));
    } }}><input placeholder="ФИО" required value={name} onChange={e => Name(e.target.value)}/><input placeholder="Должность" required value={position} onChange={e => Position(e.target.value)}/><select value={newClub || club || clubs[0]?.id || ''} onChange={e => NewClub(e.target.value)}>{clubs.map(c => <option key={c.id} value={c.id}>{c.name}</option>)}</select><button className="primary">Добавить</button></form>}<div className="scroll"><table><thead><tr><th>ФИО</th><th>Должность</th><th>Филиал</th></tr></thead><tbody>{employees.map(e => <tr key={e.id}><td>{e.name}</td><td>{e.position}</td><td>{clubs.find(c => c.id === e.club_id)?.name}</td></tr>)}</tbody></table></div></section>}
    {page === 'Оценка компетенций' && <><section className="panel"><h2>Новая оценка руководителя</h2>{write ? <form className="assessment" onSubmit={async (e) => { e.preventDefault(); try {
        const a = await request<{
            score: number;
        }>('/assessments', token, { employee_id: Number(emp), answers: Object.fromEntries(criteria.map(c => [c.id, answers[c.id] ?? 3])) });
        Notice(`Оценка сохранена: ${a.score}%`);
        Answers({});
        await load();
    }
    catch (e) {
        E(String(e));
    } }}><select required value={emp} onChange={e => Emp(e.target.value)}><option value="">Выберите сотрудника</option>{employees.map(e => <option key={e.id} value={e.id}>{e.name}</option>)}</select>{criteria.map(c => <div className="criterion" key={c.id}><div>{c.name}<small>Вес: {c.weight}</small></div><div className="choices">{[1, 2, 3, 4, 5].map(v => <button type="button" key={v} className={(answers[c.id] ?? 3) === v ? 'active' : ''} onClick={() => Answers({ ...answers, [c.id]: v })}>{v}</button>)}</div></div>)}<button className="primary">Сохранить оценку</button></form> : <p>Режим просмотра.</p>}</section><section className="panel"><h2>История оценок (до 100)</h2><table><thead><tr><th>Сотрудник</th><th>Индекс</th><th>Дата</th></tr></thead><tbody>{report?.assessments.map(a => <tr key={a.id}><td>{a.employee}</td><td>{fmt(a.score, '%')}</td><td>{new Date(a.created_at).toLocaleDateString('ru-RU')}</td></tr>)}</tbody></table></section></>}
    {page === 'Отзывы' && <section className="panel"><h2>Обратная связь (последние 100)</h2>{report?.feedback.map(f => <article className="feedback" key={f.id}><strong>{f.club} · {f.rating}/5 · рекомендация {f.recommendation}/10</strong><p>{f.comment || 'Без комментария'}</p><small>{new Date(f.created_at).toLocaleDateString('ru-RU')}</small></article>)}</section>}
    {page === 'Опрос клиентов' && <section className="panel"><h2>Публичные анкеты</h2><p>Откройте ссылку или скопируйте ее для размещения на стойке клуба.</p>{clubs.map(c => <div className="criterion" key={c.id}><div>{c.name}<small>{location.origin}/survey/{c.slug}</small></div><div className="choices"><a className="link" href={'/survey/' + c.slug} target="_blank" rel="noreferrer">Открыть</a><button onClick={async () => { try {
        await navigator.clipboard.writeText(location.origin + '/survey/' + c.slug);
        Notice('Ссылка скопирована');
    }
    catch {
        E('Скопируйте ссылку вручную');
    } }}>Копировать</button></div></div>)}</section>}
    <footer>SportHub 2.0 · Демонстрационная информационная система</footer></main></div>;
}
const match = location.pathname.match(/^\/survey\/([^/]+)\/?$/);
createRoot(document.getElementById('root')!).render(match ? <Survey slug={decodeURIComponent(match[1])}/> : <App />);
