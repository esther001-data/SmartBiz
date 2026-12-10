import { useCallback, useEffect, useState } from 'react'
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

import { apiRequest } from '../services/api'

const PAYMENT_NAMES = {
  cash: 'Cash',
  mpesa_manual: 'M-Pesa (manual)',
  credit: 'Credit',
}
const CHART_COLORS = ['#4869e8', '#18a978', '#f3a43b', '#a16ae8', '#e86d6d']

function money(value) {
  return new Intl.NumberFormat('en-KE', {
    style: 'currency',
    currency: 'KES',
    maximumFractionDigits: 2,
  }).format(Number(value) || 0)
}

function dateLabel(value) {
  return new Date(`${value}T00:00:00`).toLocaleDateString(undefined, {
    month: 'short',
    day: 'numeric',
  })
}

function CurrencyTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null
  return (
    <div className="chart-tooltip">
      <strong>{label}</strong>
      {payload.map((item) => (
        <div key={item.dataKey}><span>{item.name}</span><b>{money(item.value)}</b></div>
      ))}
    </div>
  )
}

function ChartPanel({ title, subtitle, children, wide = false }) {
  return (
    <section className={`panel-card dashboard-chart-card ${wide ? 'dashboard-chart-wide' : ''}`}>
      <div className="panel-title"><div><h2>{title}</h2><p>{subtitle}</p></div></div>
      <div className="dashboard-chart">{children}</div>
    </section>
  )
}

export default function DashboardPage({ onNavigate, onError }) {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)

  const loadDashboard = useCallback(async () => {
    try {
      setData(await apiRequest('/dashboard/'))
      onError('')
    } catch (error) {
      onError(error.message)
    } finally {
      setLoading(false)
    }
  }, [onError])

  useEffect(() => {
    void Promise.resolve().then(loadDashboard)
  }, [loadDashboard])

  if (loading && !data) return <div className="empty-state">Loading your business dashboard…</div>
  if (!data) return <div className="empty-state">Dashboard data could not be loaded.</div>

  const { financials, inventory } = data
  const salesTrend = data.sales_trend.map((row) => ({
    ...row,
    sales_value: Number(row.sales_value),
    amount_paid: Number(row.amount_paid),
  }))
  const revenueTrend = data.revenue_trend.map((row) => ({
    ...row,
    revenue: Number(row.revenue),
    payments_received: Number(row.payments_received),
  }))
  const expenseTrend = data.expense_trend.map((row) => ({
    ...row,
    expenses: Number(row.expenses),
  }))
  const productSales = data.sales_by_product.map((row) => ({
    ...row,
    sales_value: Number(row.sales_value),
  }))
  const paymentDistribution = data.payment_method_distribution.map((row) => ({
    ...row,
    sales_value: Number(row.sales_value),
  }))
  const metrics = [
    { label: 'Total revenue', value: money(financials.total_revenue), note: 'Total completed sales value' },
    { label: 'Payments received', value: money(financials.total_payments_received), note: 'Actual payments collected' },
    { label: 'Total expenses', value: money(financials.total_expenses), note: `${money(financials.today_expenses)} today` },
    { label: 'Basic net profit', value: money(financials.basic_net_profit), note: 'Revenue minus recorded expenses' },
    { label: 'Receivables', value: money(financials.outstanding_customer_balances), note: 'Outstanding customer balances' },
    { label: 'Total sales', value: financials.total_sales, note: 'Recorded transactions' },
  ]

  return (
    <>
      <div className="dashboard-period-grid">
        <article className="panel-card"><span>Today's sales</span><strong>{money(financials.today_sales_value)}</strong></article>
        <article className="panel-card"><span>This week</span><strong>{money(financials.this_week_sales_value)}</strong></article>
        <article className="panel-card"><span>This month</span><strong>{money(financials.this_month_sales_value)}</strong></article>
      </div>
      <div className="metric-grid dashboard-financial-grid">
        {metrics.map((metric) => (
          <article className="metric-card" key={metric.label}>
            <div className="metric-top"><span>{metric.label}</span></div>
            <strong>{metric.value}</strong>
            <small>{metric.note}</small>
          </article>
        ))}
      </div>
      <div className="metric-grid dashboard-inventory-grid">
        <article className="metric-card"><div className="metric-top"><span>Products</span></div><strong>{inventory.total_products}</strong><small>In your inventory</small></article>
        <article className="metric-card"><div className="metric-top"><span>Stock on hand</span></div><strong>{inventory.total_stock_quantity}</strong><small>{inventory.low_stock_products_count} low · {inventory.out_of_stock_products_count} out of stock</small></article>
        <article className="metric-card"><div className="metric-top"><span>Inventory value</span></div><strong>{money(inventory.inventory_value)}</strong><small>At latest recorded buying prices</small></article>
        <button className="metric-card dashboard-action-card" onClick={() => onNavigate('Inventory')}><span>Review inventory</span><strong>Stock details →</strong><small>View products and stock alerts</small></button>
      </div>
      <div className="dashboard-charts">
        <ChartPanel title="Daily sales" subtitle="Sales value over the last seven days">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={salesTrend}>
              <defs><linearGradient id="salesFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#4869e8" stopOpacity={0.24} /><stop offset="95%" stopColor="#4869e8" stopOpacity={0} /></linearGradient></defs>
              <CartesianGrid strokeDasharray="3 3" vertical={false} />
              <XAxis dataKey="date" tickFormatter={dateLabel} />
              <YAxis tickFormatter={(value) => `${Math.round(Number(value) / 1000)}k`} />
              <Tooltip content={<CurrencyTooltip />} />
              <Area type="monotone" dataKey="sales_value" name="Sales" stroke="#4869e8" fill="url(#salesFill)" strokeWidth={2} />
            </AreaChart>
          </ResponsiveContainer>
        </ChartPanel>
        <ChartPanel title="Revenue trend" subtitle="Sale value and actual payments received">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={revenueTrend}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} />
              <XAxis dataKey="label" />
              <YAxis tickFormatter={(value) => `${Math.round(Number(value) / 1000)}k`} />
              <Tooltip content={<CurrencyTooltip />} />
              <Legend />
              <Area type="monotone" dataKey="revenue" name="Revenue" stroke="#18a978" fill="#18a978" fillOpacity={0.12} strokeWidth={2} />
              <Area type="monotone" dataKey="payments_received" name="Received" stroke="#4869e8" fill="#4869e8" fillOpacity={0.08} strokeWidth={2} />
            </AreaChart>
          </ResponsiveContainer>
        </ChartPanel>
        <ChartPanel title="Expense trend" subtitle="Recorded expenses by month">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={expenseTrend}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} />
              <XAxis dataKey="label" />
              <YAxis tickFormatter={(value) => `${Math.round(Number(value) / 1000)}k`} />
              <Tooltip content={<CurrencyTooltip />} />
              <Bar dataKey="expenses" name="Expenses" fill="#f3a43b" radius={[5, 5, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </ChartPanel>
        <ChartPanel title="Top products" subtitle="Best-selling products by sales value">
          {data.sales_by_product.length ? (
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={productSales} layout="vertical" margin={{ left: 12 }}>
                <CartesianGrid strokeDasharray="3 3" horizontal={false} />
                <XAxis type="number" tickFormatter={(value) => `${Math.round(Number(value) / 1000)}k`} />
                <YAxis type="category" dataKey="product_name" width={90} />
                <Tooltip content={<CurrencyTooltip />} />
                <Bar dataKey="sales_value" name="Sales" fill="#4869e8" radius={[0, 5, 5, 0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : <div className="empty-state">Product sales will appear after the first sale.</div>}
        </ChartPanel>
        <ChartPanel title="Payment methods" subtitle="Distribution by total sale value" wide>
          {data.payment_method_distribution.length ? (
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={paymentDistribution}
                  dataKey="sales_value"
                  nameKey="payment_method"
                  innerRadius={58}
                  outerRadius={92}
                  paddingAngle={3}
                >
                  {data.payment_method_distribution.map((item, index) => (
                    <Cell key={item.payment_method} fill={CHART_COLORS[index % CHART_COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip formatter={(value, name) => [money(value), PAYMENT_NAMES[name] ?? name]} />
                <Legend formatter={(value) => PAYMENT_NAMES[value] ?? value} />
              </PieChart>
            </ResponsiveContainer>
          ) : <div className="empty-state">Payment methods will appear after the first sale.</div>}
        </ChartPanel>
      </div>
      <div className="overview-lower">
        <section className="panel-card stock-panel">
          <div className="panel-title"><div><h2>Stock attention</h2><p>Products at or below minimum stock levels.</p></div><button className="text-button" onClick={() => onNavigate('Inventory')}>View inventory</button></div>
          {data.stock_alerts.length ? (
            <div className="attention-list">
              {data.stock_alerts.map((product) => (
                <div className="attention-row" key={product.id}>
                  <div className="product-initial">{product.name.slice(0, 1).toUpperCase()}</div>
                  <div className="attention-name"><strong>{product.name}</strong><span>{product.sku}</span></div>
                  <span className={`stock-badge ${product.status}`}>{product.quantity === 0 ? 'Out of stock' : `${product.quantity} left`}</span>
                </div>
              ))}
            </div>
          ) : <div className="empty-state">All products are above their minimum stock levels.</div>}
        </section>
        <section className="panel-card stock-panel">
          <div className="panel-title"><div><h2>Recent sales</h2><p>Latest recorded transactions.</p></div><button className="text-button" onClick={() => onNavigate('Sales')}>View sales</button></div>
          {data.recent_sales.length ? (
            <div className="attention-list">
              {data.recent_sales.map((sale) => (
                <div className="attention-row" key={sale.id}>
                  <div className="product-initial">{sale.customer_name.slice(0, 1).toUpperCase()}</div>
                  <div className="attention-name"><strong>{sale.customer_name}</strong><span>{sale.sale_number}</span></div>
                  <span className="stock-badge in_stock">{money(sale.total_amount)}</span>
                </div>
              ))}
            </div>
          ) : <div className="empty-state">No sales recorded yet.</div>}
        </section>
      </div>
    </>
  )
}
