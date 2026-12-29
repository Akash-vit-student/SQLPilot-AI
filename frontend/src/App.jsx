
import { useEffect, useState } from 'react'
import axios from 'axios'
import {
  Database, Sparkles, ShieldCheck, Users,
  ShoppingCart, Package, IndianRupee,
  Copy, Download, Send, RefreshCw,
  BarChart3, Code2, Clock, AlertCircle,
  Layers, Activity
} from 'lucide-react'
import {
  ResponsiveContainer, AreaChart, Area,
  BarChart, Bar, PieChart, Pie, Cell,
  XAxis, YAxis, CartesianGrid, Tooltip
} from 'recharts'
import './App.css'

const API = (
  import.meta.env.VITE_API_URL ||
  'http://localhost:8000'
).replace(/\/$/, '')

const COLORS = [
  '#6366f1', '#22c55e', '#f59e0b',
  '#06b6d4', '#ec4899'
]

const currency = (value) =>
  new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    maximumFractionDigits: 0
  }).format(value || 0)

const compact = (value) =>
  new Intl.NumberFormat('en-IN', {
    notation: 'compact',
    maximumFractionDigits: 1
  }).format(value || 0)

function Metric({ icon, label, value, color }) {
  const Icon = icon

  return (
    <div className="metric-card">
      <div className="metric-top">
        <span>{label}</span>
        <div
          className="metric-icon"
          style={{ color }}
        >
          <Icon size={21} />
        </div>
      </div>
      <h2>{value}</h2>
      <small>Synthetic business dataset</small>
    </div>
  )
}

function App() {
  const [dashboard, setDashboard] = useState(null)
  const [health, setHealth] = useState(null)
  const [examples, setExamples] = useState([])
  const [question, setQuestion] = useState('')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [connectionError, setConnectionError] = useState('')
  const [copied, setCopied] = useState(false)
  const [history, setHistory] = useState([])
  const [schema, setSchema] = useState('')
  const [showSchema, setShowSchema] = useState(false)

  async function loadDashboard() {
    setConnectionError('')

    try {
      const [healthRes, dashboardRes, examplesRes] =
        await Promise.all([
          axios.get(`${API}/api/health`, { timeout: 60000 }),
          axios.get(`${API}/api/dashboard`, { timeout: 60000 }),
          axios.get(`${API}/api/examples`, { timeout: 60000 })
        ])

      setHealth(healthRes.data)
      setDashboard(dashboardRes.data)
      setExamples(examplesRes.data.questions)
    } catch {
      setHealth(null)
      setConnectionError(
        'Unable to connect to the backend. Start FastAPI and retry.'
      )
    }
  }

  useEffect(() => {
  const controller = new AbortController()

  async function initializeDashboard() {
    try {
      const config = {
        timeout: 60000,
        signal: controller.signal
      }

      const [healthRes, dashboardRes, examplesRes] =
        await Promise.all([
          axios.get(`${API}/api/health`, config),
          axios.get(`${API}/api/dashboard`, config),
          axios.get(`${API}/api/examples`, config)
        ])

      if (controller.signal.aborted) return

      setHealth(healthRes.data)
      setDashboard(dashboardRes.data)
      setExamples(examplesRes.data.questions ?? [])
      setConnectionError('')
    } catch {
      if (controller.signal.aborted) return

      setHealth(null)
      setConnectionError(
        'Unable to connect to the backend. Start FastAPI and retry.'
      )
    }
  }

  initializeDashboard()

  return () => controller.abort()
}, [])

  async function askQuestion(text = question) {
    const input = text.trim()

    if (input.length < 3 || loading) return

    setQuestion(input)
    setLoading(true)
    setError('')
    setResult(null)
    setCopied(false)

    try {
      const response = await axios.post(
        `${API}/api/query`,
        { question: input },
        { timeout: 120000 }
      )

      setResult(response.data)

      setHistory(previous => [
        {
          question: input,
          time: new Date().toLocaleTimeString()
        },
        ...previous
      ].slice(0, 8))
    } catch (err) {
      const detail = err.response?.data?.detail

      setError(
        typeof detail === 'string'
          ? detail
          : 'Unable to process the question. Please try again.'
      )
    } finally {
      setLoading(false)
    }
  }

  async function copySQL() {
    if (!result) return

    try {
      await navigator.clipboard.writeText(result.sql)
      setCopied(true)
      setTimeout(() => setCopied(false), 2000)
    } catch {
      setError('Clipboard unavailable. Copy the SQL manually.')
    }
  }

  function exportCSV() {
    if (!result) return

    const escapeCell = (value) => {
      let text = String(value ?? '')

      // Protect spreadsheet users from formula injection.
      if (
        typeof value === 'string' &&
        /^[\s]*[=+\-@\t\r\n]/.test(text)
      ) {
        text = "'" + text
      }

      return '"' + text.replace(/"/g, '""') + '"'
    }

    const csv = [
      result.columns.map(escapeCell).join(','),
      ...result.rows.map(
        row => row.map(escapeCell).join(',')
      )
    ].join('\r\n')

    const blob = new Blob(
      ['\uFEFF', csv],
      { type: 'text/csv;charset=utf-8;' }
    )

    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')

    link.href = url
    link.download = 'sqlpilot-results.csv'
    document.body.appendChild(link)
    link.click()
    link.remove()
    setTimeout(() => URL.revokeObjectURL(url), 1000)
  }

  async function toggleSchema() {
    if (showSchema) {
      setShowSchema(false)
      return
    }

    try {
      const response = await axios.get(
        `${API}/api/schema`
      )

      setSchema(response.data.schema)
      setShowSchema(true)
    } catch {
      setError('Unable to load database schema.')
    }
  }

  const chartData = result
    ? result.rows
        .filter(row =>
          typeof row[1] === 'number' &&
          Number.isFinite(row[1])
        )
        .slice(0, 20)
        .map(row => ({
          name: String(row[0]),
          value: row[1]
        }))
    : []

  const showChart =
    result &&
    result.chart_type !== 'table' &&
    result.columns.length === 2 &&
    chartData.length > 0

  const tooltipStyle = {
    backgroundColor: '#172033',
    border: '1px solid #334155',
    borderRadius: '10px',
    color: '#ffffff'
  }

  return (
    <div className="app-layout">

      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">
            <Database size={25} />
          </div>
          <div>
            <h2>SQLPilot AI</h2>
            <span>Analytics workspace</span>
          </div>
        </div>

        <div className="nav-label">WORKSPACE</div>

        <a className="nav-item active" href="#overview">
          <BarChart3 size={19} />
          Overview
        </a>

        <a className="nav-item" href="#assistant">
          <Sparkles size={19} />
          AI Assistant
        </a>

        <button
          className="nav-item"
          onClick={toggleSchema}
        >
          <Layers size={19} />
          Database Schema
        </button>

        <a
          className="nav-item"
          href={`${API}/docs`}
          target="_blank"
          rel="noreferrer"
        >
          <Code2 size={19} />
          API Documentation
        </a>

        <div className="nav-label">RECENT QUERIES</div>

        {history.length === 0 && (
          <p className="muted history-empty">
            Your recent questions will appear here.
          </p>
        )}

        {history.map((item, index) => (
          <button
            className="history-item"
            key={index}
            disabled={loading}
            onClick={() => askQuestion(item.question)}
          >
            <Clock size={14} />
            <span>{item.question}</span>
          </button>
        ))}

        <div className="sidebar-footer">
          <ShieldCheck size={22} />
          <div>
            <strong>Read-only engine</strong>
            <small>SQL safety guard enabled</small>
          </div>
        </div>
      </aside>

      <main className="main-content">

        <header className="topbar">
          <div>
            <span className="eyebrow">
              INTELLIGENT BUSINESS ANALYTICS
            </span>
            <h1>Analytics Overview</h1>
            <p>
              Turn business questions into actionable insights.
            </p>
          </div>

          <div className="topbar-actions">
            <span className={
              health ? 'status online' : 'status offline'
            }>
              <Activity size={15} />
              {health ? 'System online' : 'Offline'}
            </span>

            <button
              className="icon-button"
              onClick={loadDashboard}
              title="Refresh dashboard"
            >
              <RefreshCw size={19} />
            </button>
          </div>
        </header>

        {connectionError && (
          <div className="error-box">
            <AlertCircle size={20} />
            {connectionError}
          </div>
        )}

        <section id="overview">

          <div className="section-heading">
            <h2>Business performance</h2>
            <span className="muted">2025 – 2026</span>
          </div>

          <div className="metrics-grid">

            <Metric
              icon={IndianRupee}
              label="Total Revenue"
              value={dashboard
                ? currency(dashboard.total_revenue)
                : '—'}
              color="#22c55e"
            />

            <Metric
              icon={Users}
              label="Total Customers"
              value={dashboard?.customers?.toLocaleString() ?? '—'}
              color="#818cf8"
            />

            <Metric
              icon={ShoppingCart}
              label="Total Orders"
              value={dashboard?.orders?.toLocaleString() ?? '—'}
              color="#38bdf8"
            />

            <Metric
              icon={Package}
              label="Total Products"
              value={dashboard?.products ?? '—'}
              color="#f59e0b"
            />

          </div>

          {dashboard && (
            <div className="charts-grid">

              <div className="panel">
                <h3>Revenue trend</h3>
                <p className="muted">
                  Monthly successful payments
                </p>

                <ResponsiveContainer width="100%" height={260}>
                  <AreaChart data={dashboard.monthly_sales}>
                    <defs>
                      <linearGradient
                        id="revenueFill"
                        x1="0" y1="0" x2="0" y2="1"
                      >
                        <stop
                          offset="0%"
                          stopColor="#6366f1"
                          stopOpacity={0.45}
                        />
                        <stop
                          offset="100%"
                          stopColor="#6366f1"
                          stopOpacity={0}
                        />
                      </linearGradient>
                    </defs>

                    <CartesianGrid
                      stroke="#263247"
                      strokeDasharray="3 3"
                      vertical={false}
                    />

                    <XAxis
                      dataKey="month"
                      stroke="#94a3b8"
                      fontSize={11}
                      minTickGap={25}
                    />

                    <YAxis
                      stroke="#94a3b8"
                      fontSize={11}
                      tickFormatter={compact}
                    />

                    <Tooltip
                      contentStyle={tooltipStyle}
                      formatter={value => currency(value)}
                    />

                    <Area
                      type="monotone"
                      dataKey="revenue"
                      stroke="#818cf8"
                      strokeWidth={3}
                      fill="url(#revenueFill)"
                    />
                  </AreaChart>
                </ResponsiveContainer>
              </div>

              <div className="panel">
                <h3>Order distribution</h3>
                <p className="muted">
                  Orders grouped by status
                </p>

                <ResponsiveContainer width="100%" height={210}>
                  <PieChart>
                    <Pie
                      data={dashboard.order_status}
                      dataKey="count"
                      nameKey="status"
                      innerRadius={55}
                      outerRadius={85}
                      paddingAngle={4}
                    >
                      {dashboard.order_status.map((item, index) => (
                        <Cell
                          key={item.status}
                          fill={COLORS[index % COLORS.length]}
                        />
                      ))}
                    </Pie>

                    <Tooltip contentStyle={tooltipStyle} />
                  </PieChart>
                </ResponsiveContainer>

                <div className="legend">
                  {dashboard.order_status.map((item, index) => (
                    <span key={item.status}>
                      <i style={{
                        background: COLORS[index % COLORS.length]
                      }} />
                      {item.status}: {item.count}
                    </span>
                  ))}
                </div>
              </div>

              <div className="panel full-width">
                <h3>Revenue by category</h3>
                <p className="muted">
                  Sales from completed orders
                </p>

                <ResponsiveContainer width="100%" height={250}>
                  <BarChart data={dashboard.category_sales}>
                    <CartesianGrid
                      stroke="#263247"
                      strokeDasharray="3 3"
                      vertical={false}
                    />

                    <XAxis
                      dataKey="category"
                      stroke="#94a3b8"
                      fontSize={11}
                    />

                    <YAxis
                      stroke="#94a3b8"
                      tickFormatter={compact}
                      fontSize={11}
                    />

                    <Tooltip
                      contentStyle={tooltipStyle}
                      formatter={value => currency(value)}
                    />

                    <Bar
                      dataKey="revenue"
                      radius={[6, 6, 0, 0]}
                    >
                      {dashboard.category_sales.map((item, index) => (
                        <Cell
                          key={item.category}
                          fill={COLORS[index % COLORS.length]}
                        />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>

            </div>
          )}
        </section>

        <section id="assistant" className="assistant-section">

          <div className="section-heading">
            <h2>
              <Sparkles size={23} />
              AI Analytics Assistant
            </h2>
            <span className="ai-tag">Powered by Gemini</span>
          </div>

          <div className="panel assistant-panel">

            <h3>Ask your database anything</h3>

            <p className="muted">
              Ask a business question in plain English.
              SQLPilot generates and validates the SQL
              before executing it.
            </p>

            <form onSubmit={event => {
              event.preventDefault()
              askQuestion()
            }}>

              <textarea
                value={question}
                onChange={event =>
                  setQuestion(event.target.value)
                }
                placeholder="Example: Show the top 5 products by sales..."
                maxLength={1000}
                rows={3}
              />

              <div className="form-footer">
                <span className="muted">
                  <ShieldCheck size={15} />
                  Read-only queries only
                </span>

                <button
                  type="submit"
                  className="primary-button"
                  disabled={loading || question.trim().length < 3}
                >
                  {loading
                    ? <RefreshCw size={18} className="spin" />
                    : <Send size={18} />}

                  {loading
                    ? 'Analyzing...'
                    : 'Generate Insights'}
                </button>
              </div>

            </form>

            <div className="examples">
              <span className="nav-label">
                SUGGESTED QUESTIONS
              </span>

              <div className="example-grid">
                {examples.slice(0, 8).map(item => (
                  <button
                    key={item}
                    disabled={loading}
                    onClick={() => askQuestion(item)}
                  >
                    {item}
                  </button>
                ))}
              </div>
            </div>

          </div>

          {loading && (
            <div className="panel loading-panel">
              <RefreshCw size={28} className="spin" />
              <h3>Analyzing your question</h3>
              <p className="muted">
                Generating SQL, validating security
                and retrieving results.
              </p>
            </div>
          )}

          {error && (
            <div className="error-box">
              <AlertCircle size={22} />
              {error}
            </div>
          )}

          {result && (
            <div className="results">

              <div className="panel">
                <div className="result-header">
                  <h3>
                    <Code2 size={20} />
                    Generated SQL
                  </h3>

                  <button
                    className="secondary-button"
                    onClick={copySQL}
                  >
                    <Copy size={16} />
                    {copied ? 'Copied!' : 'Copy SQL'}
                  </button>
                </div>

                <pre className="sql-code">
                  {result.sql}
                </pre>

                <div className="result-meta">
                  <span className="security-label">
                    <ShieldCheck size={17} />
                    Security: {result.security_status}
                  </span>

                  <span>
                    <Clock size={15} />
                    SQL: {result.execution_time_ms} ms
                  </span>

                  <span>
                    Total: {result.total_time_ms} ms
                  </span>

                  <span>
                    Attempts: {result.attempts}
                  </span>

                  {result.auto_corrected && (
                    <span className="security-label">
                      Auto-corrected
                    </span>
                  )}
                </div>
              </div>

              <div className="panel explanation">
                <h3>
                  <Sparkles size={20} />
                  AI Explanation
                </h3>
                <p>{result.explanation}</p>
              </div>

              {showChart && (
                <div className="panel">
                  <h3>Query visualization</h3>
                  <p className="muted">
                    Showing up to 20 numeric results
                  </p>

                  <ResponsiveContainer width="100%" height={300}>
                    {result.chart_type === 'line' ? (
                      <AreaChart data={chartData}>
                        <XAxis
                          dataKey="name"
                          stroke="#94a3b8"
                        />
                        <YAxis
                          stroke="#94a3b8"
                          tickFormatter={compact}
                        />
                        <Tooltip contentStyle={tooltipStyle} />
                        <Area
                          dataKey="value"
                          stroke="#818cf8"
                          fill="#6366f1"
                          fillOpacity={0.25}
                        />
                      </AreaChart>
                    ) : result.chart_type === 'pie' &&
                        chartData.every(item => item.value >= 0) &&
                        chartData.some(item => item.value > 0) ? (
                      <PieChart>
                        <Pie
                          data={chartData}
                          dataKey="value"
                          nameKey="name"
                          outerRadius={100}
                          label
                        >
                          {chartData.map((item, index) => (
                            <Cell
                              key={index}
                              fill={COLORS[index % COLORS.length]}
                            />
                          ))}
                        </Pie>
                        <Tooltip contentStyle={tooltipStyle} />
                      </PieChart>
                    ) : (
                      <BarChart data={chartData}>
                        <CartesianGrid
                          stroke="#263247"
                          vertical={false}
                        />
                        <XAxis
                          dataKey="name"
                          stroke="#94a3b8"
                          fontSize={10}
                        />
                        <YAxis
                          stroke="#94a3b8"
                          tickFormatter={compact}
                        />
                        <Tooltip contentStyle={tooltipStyle} />
                        <Bar
                          dataKey="value"
                          fill="#818cf8"
                          radius={[5, 5, 0, 0]}
                        />
                      </BarChart>
                    )}
                  </ResponsiveContainer>
                </div>
              )}

              <div className="panel">
                <div className="result-header">
                  <div>
                    <h3>Query Results</h3>
                    <p className="muted">
                      {result.row_count} rows returned
                      {result.truncated
                        ? ' · Limited to 100 rows'
                        : ''}
                    </p>
                  </div>

                  <button
                    className="secondary-button"
                    onClick={exportCSV}
                  >
                    <Download size={17} />
                    Export CSV
                  </button>
                </div>

                <div className="table-wrapper">
                  <table>
                    <thead>
                      <tr>
                        <th>#</th>
                        {result.columns.map((column, index) => (
                          <th key={index}>{column}</th>
                        ))}
                      </tr>
                    </thead>

                    <tbody>
                      {result.rows.map((row, index) => (
                        <tr key={index}>
                          <td>{index + 1}</td>
                          {row.map((value, cellIndex) => (
                            <td key={cellIndex}>
                              {value === null
                                ? 'NULL'
                                : typeof value === 'number'
                                  ? value.toLocaleString('en-IN', {
                                      maximumFractionDigits: 4
                                    })
                                  : String(value)}
                            </td>
                          ))}
                        </tr>
                      ))}
                    </tbody>
                  </table>

                  {result.rows.length === 0 && (
                    <p className="empty-result">
                      No matching records found.
                    </p>
                  )}
                </div>
              </div>

            </div>
          )}

        </section>

        {showSchema && (
          <section className="panel schema-panel">
            <div className="result-header">
              <h3>Database Schema</h3>
              <button
                className="secondary-button"
                onClick={() => setShowSchema(false)}
              >
                Close
              </button>
            </div>
            <pre className="sql-code">{schema}</pre>
          </section>
        )}

        <footer>
          SQLPilot AI · React + FastAPI + Gemini + SQLite
          <br />
          Portfolio project using synthetic business data.
          AI-generated queries may require verification.
        </footer>

      </main>
    </div>
  )
}

export default App
