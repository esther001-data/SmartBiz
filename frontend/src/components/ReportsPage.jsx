import { useCallback, useEffect, useState } from 'react'

import { apiRequest } from '../services/api'

const PAYMENT_NAMES = {
  cash: 'Cash',
  mpesa_manual: 'M-Pesa (manual)',
  credit: 'Credit',
}

const CATEGORY_NAMES = {
  rent: 'Rent',
  salaries: 'Salaries',
  transport: 'Transport',
  electricity: 'Electricity',
  water: 'Water',
  internet: 'Internet',
  stock_purchases: 'Stock purchases',
  maintenance: 'Maintenance',
  other: 'Other expenses',
}

function localDate(value) {
  const date = new Date(value)
  date.setMinutes(date.getMinutes() - date.getTimezoneOffset())
  return date.toISOString().slice(0, 10)
}

function firstOfMonth() {
  const date = new Date()
  date.setDate(1)
  return localDate(date)
}

function money(value) {
  return new Intl.NumberFormat('en-KE', {
    style: 'currency',
    currency: 'KES',
    maximumFractionDigits: 2,
  }).format(Number(value) || 0)
}

function formatDate(value) {
  return new Date(`${value}T00:00:00`).toLocaleDateString()
}

function ReportCard({ title, children }) {
  return (
    <section className="panel-card report-card">
      <div className="panel-title"><div><h2>{title}</h2></div></div>
      {children}
    </section>
  )
}

function EmptyTable({ message }) {
  return <div className="empty-state">{message}</div>
}

export default function ReportsPage({ onError }) {
  const [startDate, setStartDate] = useState(firstOfMonth)
  const [endDate, setEndDate] = useState(() => localDate(new Date()))
  const [report, setReport] = useState(null)
  const [loading, setLoading] = useState(true)

  const loadReport = useCallback(async () => {
    const params = new URLSearchParams()
    if (startDate) params.set('start_date', startDate)
    if (endDate) params.set('end_date', endDate)
    setLoading(true)
    try {
      setReport(await apiRequest(`/reports/?${params.toString()}`))
      onError('')
    } catch (error) {
      onError(error.message)
    } finally {
      setLoading(false)
    }
  }, [endDate, onError, startDate])

  useEffect(() => {
    void Promise.resolve().then(loadReport)
  }, [loadReport])

  return (
    <>
      <section className="panel-card reports-filter">
        <div><h2>Report period</h2><p>Choose the dates used for sales and expense summaries.</p></div>
        <div className="reports-date-controls">
          <label className="field"><span>From</span><input className="form-control" type="date" value={startDate} onChange={(event) => setStartDate(event.target.value)} /></label>
          <label className="field"><span>To</span><input className="form-control" type="date" value={endDate} onChange={(event) => setEndDate(event.target.value)} /></label>
        </div>
      </section>
      {loading && !report ? <div className="empty-state">Loading financial reports…</div> : !report ? (
        <div className="empty-state">Financial reports could not be loaded. Check the error message above and try again.</div>
      ) : (
        <>
          {loading && <div className="alert alert-info py-2" role="status">Updating report…</div>}
          <div className="metric-grid reports-metrics">
            <article className="metric-card"><div className="metric-top"><span>Revenue</span></div><strong>{money(report.summary.revenue)}</strong><small>{report.summary.sales_count} sales in range</small></article>
            <article className="metric-card"><div className="metric-top"><span>Payments received</span></div><strong>{money(report.summary.payments_received)}</strong><small>Actual collected amounts</small></article>
            <article className="metric-card"><div className="metric-top"><span>Expenses</span></div><strong>{money(report.summary.expenses)}</strong><small>Recorded expenses in range</small></article>
            <article className="metric-card"><div className="metric-top"><span>Basic net profit</span></div><strong>{money(report.summary.basic_net_profit)}</strong><small>Revenue less expenses</small></article>
            <article className="metric-card"><div className="metric-top"><span>Receivables</span></div><strong>{money(report.summary.outstanding_customer_balances)}</strong><small>Current business-wide balance</small></article>
          </div>
          <div className="reports-grid">
            <ReportCard title="Daily sales">
              {report.daily_sales.length ? (
                <div className="table-responsive"><table className="table align-middle smart-table report-table">
                  <thead><tr><th>DATE</th><th>SALES</th><th>REVENUE</th><th>RECEIVED</th></tr></thead>
                  <tbody>{report.daily_sales.map((row) => <tr key={row.date}><td>{formatDate(row.date)}</td><td>{row.sales_count}</td><td>{money(row.revenue)}</td><td>{money(row.payments_received)}</td></tr>)}</tbody>
                </table></div>
              ) : <EmptyTable message="No sales in this period." />}
            </ReportCard>
            <ReportCard title="Weekly sales">
              {report.weekly_sales.length ? (
                <div className="table-responsive"><table className="table align-middle smart-table report-table">
                  <thead><tr><th>WEEK STARTING</th><th>SALES</th><th>REVENUE</th><th>RECEIVED</th></tr></thead>
                  <tbody>{report.weekly_sales.map((row) => <tr key={row.week_start}><td>{formatDate(row.week_start)}</td><td>{row.sales_count}</td><td>{money(row.revenue)}</td><td>{money(row.payments_received)}</td></tr>)}</tbody>
                </table></div>
              ) : <EmptyTable message="No sales in this period." />}
            </ReportCard>
            <ReportCard title="Monthly sales">
              {report.monthly_sales.length ? (
                <div className="table-responsive"><table className="table align-middle smart-table report-table">
                  <thead><tr><th>MONTH</th><th>SALES</th><th>REVENUE</th><th>RECEIVED</th></tr></thead>
                  <tbody>{report.monthly_sales.map((row) => <tr key={row.month}><td>{row.label}</td><td>{row.sales_count}</td><td>{money(row.revenue)}</td><td>{money(row.payments_received)}</td></tr>)}</tbody>
                </table></div>
              ) : <EmptyTable message="No sales in this period." />}
            </ReportCard>
            <ReportCard title="Payment summary">
              {report.payment_summary.length ? (
                <div className="table-responsive"><table className="table align-middle smart-table report-table">
                  <thead><tr><th>METHOD</th><th>SALES</th><th>SALE VALUE</th><th>RECEIVED</th></tr></thead>
                  <tbody>{report.payment_summary.map((row) => <tr key={row.payment_method}><td>{PAYMENT_NAMES[row.payment_method] ?? row.payment_method}</td><td>{row.sales_count}</td><td>{money(row.sales_value)}</td><td>{money(row.payments_received)}</td></tr>)}</tbody>
                </table></div>
              ) : <EmptyTable message="No payment records in this period." />}
            </ReportCard>
            <ReportCard title="Expenses by category">
              {report.expense_by_category.length ? (
                <div className="table-responsive"><table className="table align-middle smart-table report-table">
                  <thead><tr><th>CATEGORY</th><th>RECORDS</th><th>TOTAL</th></tr></thead>
                  <tbody>{report.expense_by_category.map((row) => <tr key={row.category}><td>{CATEGORY_NAMES[row.category] ?? row.category}</td><td>{row.expense_count}</td><td>{money(row.total)}</td></tr>)}</tbody>
                </table></div>
              ) : <EmptyTable message="No expenses in this period." />}
            </ReportCard>
            <ReportCard title="Product sales">
              {report.product_sales.length ? (
                <div className="table-responsive"><table className="table align-middle smart-table report-table">
                  <thead><tr><th>PRODUCT</th><th>SKU</th><th>QTY SOLD</th><th>SALES VALUE</th></tr></thead>
                  <tbody>{report.product_sales.map((row) => <tr key={`${row.product_sku}-${row.product_name}`}><td>{row.product_name}</td><td>{row.product_sku}</td><td>{row.quantity_sold}</td><td>{money(row.sales_value)}</td></tr>)}</tbody>
                </table></div>
              ) : <EmptyTable message="No product sales in this period." />}
            </ReportCard>
          </div>
          <p className="report-note">Basic net profit is a simplified estimate: sales value minus recorded expenses. It does not include cost of goods sold, taxes, or other accounting adjustments. Receivables show the current total and are not date-filtered.</p>
        </>
      )}
    </>
  )
}
