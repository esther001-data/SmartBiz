import { useCallback, useEffect, useState } from 'react'
import { Plus, Search, Trash2, X } from 'lucide-react'

import { apiRequest } from '../services/api'

const CATEGORIES = [
  ['rent', 'Rent'],
  ['salaries', 'Salaries'],
  ['transport', 'Transport'],
  ['electricity', 'Electricity'],
  ['water', 'Water'],
  ['internet', 'Internet'],
  ['stock_purchases', 'Stock purchases'],
  ['maintenance', 'Maintenance'],
  ['other', 'Other expenses'],
]

const PAYMENT_METHODS = [
  ['cash', 'Cash'],
  ['mpesa_manual', 'M-Pesa (manual)'],
  ['bank_transfer', 'Bank transfer'],
  ['other', 'Other'],
]

function today() {
  const date = new Date()
  date.setMinutes(date.getMinutes() - date.getTimezoneOffset())
  return date.toISOString().slice(0, 10)
}

function money(value) {
  return new Intl.NumberFormat('en-KE', {
    style: 'currency',
    currency: 'KES',
    maximumFractionDigits: 2,
  }).format(Number(value) || 0)
}

function categoryName(value) {
  return CATEGORIES.find(([key]) => key === value)?.[1] ?? value
}

function paymentName(value) {
  return PAYMENT_METHODS.find(([key]) => key === value)?.[1] ?? value
}

export default function ExpensesPage({ onFlash, onError }) {
  const [expenses, setExpenses] = useState([])
  const [summary, setSummary] = useState({ total_expenses: '0.00', expense_count: 0, by_category: [] })
  const [search, setSearch] = useState('')
  const [startDate, setStartDate] = useState('')
  const [endDate, setEndDate] = useState('')
  const [loading, setLoading] = useState(true)
  const [editing, setEditing] = useState(null)
  const [busy, setBusy] = useState(false)

  const loadExpenses = useCallback(async () => {
    const params = new URLSearchParams()
    if (search.trim()) params.set('search', search.trim())
    if (startDate) params.set('start_date', startDate)
    if (endDate) params.set('end_date', endDate)
    const query = params.toString()
    const suffix = query ? `?${query}` : ''
    try {
      const [expenseData, summaryData] = await Promise.all([
        apiRequest(`/expenses/${suffix}`),
        apiRequest(`/expenses/summary/${suffix}`),
      ])
      setExpenses(expenseData)
      setSummary(summaryData)
      onError('')
    } catch (error) {
      onError(error.message)
    } finally {
      setLoading(false)
    }
  }, [endDate, onError, search, startDate])

  useEffect(() => {
    void Promise.resolve().then(loadExpenses)
  }, [loadExpenses])

  useEffect(() => {
    const open = () => setEditing({})
    window.addEventListener('smartbiz:add-expense', open)
    return () => window.removeEventListener('smartbiz:add-expense', open)
  }, [])

  const saveExpense = async (event) => {
    event.preventDefault()
    setBusy(true)
    onError('')
    const data = Object.fromEntries(new FormData(event.currentTarget).entries())
    try {
      await apiRequest(editing.id ? `/expenses/${editing.id}/` : '/expenses/', {
        method: editing.id ? 'PATCH' : 'POST',
        body: data,
      })
      setEditing(null)
      await loadExpenses()
      onFlash(editing.id ? 'Expense updated.' : 'Expense recorded.')
    } catch (error) {
      onError(error.message)
    } finally {
      setBusy(false)
    }
  }

  const deleteExpense = async (expense) => {
    if (!window.confirm(`Delete "${expense.title}"?`)) return
    onError('')
    try {
      await apiRequest(`/expenses/${expense.id}/`, { method: 'DELETE' })
      await loadExpenses()
      onFlash('Expense deleted.')
    } catch (error) {
      onError(error.message)
    }
  }

  return (
    <>
      <div className="metric-grid">
        <article className="metric-card">
          <div className="metric-top"><span>Total expenses</span></div>
          <strong>{loading ? '—' : money(summary.total_expenses)}</strong>
          <small>For the selected date range</small>
        </article>
        <article className="metric-card">
          <div className="metric-top"><span>Expense records</span></div>
          <strong>{loading ? '—' : summary.expense_count}</strong>
          <small>For the selected date range</small>
        </article>
        {summary.by_category.slice(0, 2).map((item) => (
          <article className="metric-card" key={item.category}>
            <div className="metric-top"><span>{categoryName(item.category)}</span></div>
            <strong>{loading ? '—' : money(item.total)}</strong>
            <small>{item.count} {item.count === 1 ? 'record' : 'records'}</small>
          </article>
        ))}
      </div>
      <section className="panel-card data-panel">
        <div className="table-toolbar">
          <div><h2>Expense records</h2><p>{expenses.length} matching expenses</p></div>
          <label className="search-box">
            <Search size={16} />
            <input
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              placeholder="Search title, description or category"
            />
          </label>
        </div>
        <div className="expense-filters">
          <label className="field"><span>From</span><input className="form-control" type="date" value={startDate} onChange={(event) => setStartDate(event.target.value)} /></label>
          <label className="field"><span>To</span><input className="form-control" type="date" value={endDate} onChange={(event) => setEndDate(event.target.value)} /></label>
          <button className="btn btn-light" onClick={() => { setStartDate(''); setEndDate('') }}>Clear dates</button>
        </div>
        {loading ? <div className="empty-state">Loading expenses…</div> : expenses.length === 0 ? (
          <div className="empty-state">No expenses match these filters. Record an expense to get started.</div>
        ) : (
          <div className="table-responsive">
            <table className="table align-middle smart-table">
              <thead><tr><th>EXPENSE</th><th>CATEGORY</th><th>PAYMENT</th><th>DATE</th><th>AMOUNT</th><th /></tr></thead>
              <tbody>
                {expenses.map((expense) => (
                  <tr key={expense.id}>
                    <td><div className="table-product"><div className="product-initial">{expense.title.slice(0, 1).toUpperCase()}</div><div><strong>{expense.title}</strong><span>{expense.description || paymentName(expense.payment_method)}</span></div></div></td>
                    <td>{categoryName(expense.category)}</td>
                    <td>{paymentName(expense.payment_method)}</td>
                    <td>{new Date(`${expense.date}T00:00:00`).toLocaleDateString()}</td>
                    <td>{money(expense.amount)}</td>
                    <td className="text-end">
                      <button className="btn btn-sm btn-outline-secondary me-1" onClick={() => setEditing(expense)}>Edit</button>
                      <button className="btn btn-sm btn-outline-danger" aria-label={`Delete ${expense.title}`} onClick={() => deleteExpense(expense)}><Trash2 size={14} /></button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
      {editing && (
        <div className="modal-backdrop-custom" onMouseDown={(event) => { if (event.target === event.currentTarget) setEditing(null) }}>
          <section className="modal-card" role="dialog" aria-modal="true" aria-labelledby="expense-modal-title">
            <header><h2 id="expense-modal-title">{editing.id ? 'Edit expense' : 'Record expense'}</h2><button className="btn-close" aria-label="Close" onClick={() => setEditing(null)} /></header>
            <form className="form-stack" onSubmit={saveExpense}>
              <label className="field"><span>Expense title</span><input className="form-control" name="title" defaultValue={editing.title ?? ''} required maxLength={180} /></label>
              <label className="field"><span>Description <small>Optional</small></span><textarea className="form-control" name="description" rows="2" defaultValue={editing.description ?? ''} /></label>
              <div className="form-row">
                <label className="field"><span>Category</span><select className="form-select" name="category" defaultValue={editing.category ?? 'other'}>{CATEGORIES.map(([key, label]) => <option value={key} key={key}>{label}</option>)}</select></label>
                <label className="field"><span>Amount (KES)</span><input className="form-control" type="number" name="amount" min="0.01" step="0.01" defaultValue={editing.amount ?? ''} required /></label>
              </div>
              <div className="form-row">
                <label className="field"><span>Payment method</span><select className="form-select" name="payment_method" defaultValue={editing.payment_method ?? 'cash'}>{PAYMENT_METHODS.map(([key, label]) => <option value={key} key={key}>{label}</option>)}</select></label>
                <label className="field"><span>Date</span><input className="form-control" type="date" name="date" defaultValue={editing.date ?? today()} required /></label>
              </div>
              <div className="modal-actions"><button type="button" className="btn btn-light" onClick={() => setEditing(null)}><X size={15} /> Cancel</button><button className="btn btn-primary" disabled={busy}><Plus size={15} /> {busy ? 'Saving…' : 'Save expense'}</button></div>
            </form>
          </section>
        </div>
      )}
    </>
  )
}
