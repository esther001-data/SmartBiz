import { useCallback, useEffect, useMemo, useState } from 'react'
import { Plus, Search, X } from 'lucide-react'

import { apiRequest } from '../services/api'

const PAYMENT_LABELS = {
  cash: 'Cash',
  mpesa_manual: 'M-Pesa (manual)',
  credit: 'Credit',
}

export default function SalesPage({
  products,
  customers,
  loadingData,
  onRefreshData,
  onFlash,
  onError,
}) {
  const [sales, setSales] = useState([])
  const [loadingSales, setLoadingSales] = useState(true)
  const [search, setSearch] = useState('')
  const [modalOpen, setModalOpen] = useState(false)
  const [receipt, setReceipt] = useState(null)

  const loadSales = useCallback(async () => {
    try {
      const data = await apiRequest('/sales/')
      setSales(data)
      onError('')
    } catch (error) {
      onError(error.message)
    } finally {
      setLoadingSales(false)
    }
  }, [onError])

  useEffect(() => {
    void Promise.resolve().then(loadSales)
  }, [loadSales])

  useEffect(() => {
    const open = () => setModalOpen(true)
    window.addEventListener('smartbiz:add-sale', open)
    return () => window.removeEventListener('smartbiz:add-sale', open)
  }, [])

  const visibleSales = useMemo(() => {
    const query = search.trim().toLowerCase()
    if (!query) return sales
    return sales.filter((sale) =>
      `${sale.sale_number} ${sale.customer_name} ${sale.payment_method}`
        .toLowerCase()
        .includes(query),
    )
  }, [sales, search])

  const submitSale = async (saleData) => {
    onError('')
    try {
      const createdSale = await apiRequest('/sales/', {
        method: 'POST',
        body: saleData,
      })
      setModalOpen(false)
      setReceipt(createdSale)
      await Promise.all([loadSales(), onRefreshData()])
      onFlash(`Sale ${createdSale.sale_number} recorded.`)
    } catch (error) {
      onError(error.message)
      throw error
    }
  }

  return (
    <>
      <section className="panel-card data-panel">
        <div className="table-toolbar">
          <div>
            <h2>Sales history</h2>
            <p>{sales.length} recorded sales</p>
          </div>
          <label className="search-box">
            <Search size={16} />
            <input
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              placeholder="Search sale, customer, payment"
            />
          </label>
        </div>
        {loadingSales || loadingData ? (
          <div className="empty-state">Loading sales and business records…</div>
        ) : visibleSales.length === 0 ? (
          <div className="empty-state">
            {sales.length ? 'No sales match your search.' : 'No sales recorded yet. Start a sale to see it here.'}
          </div>
        ) : (
          <div className="table-responsive">
            <table className="table align-middle smart-table sales-table">
              <thead>
                <tr>
                  <th>SALE</th>
                  <th>CUSTOMER</th>
                  <th>PAYMENT</th>
                  <th>TOTAL</th>
                  <th>PAID</th>
                  <th>STATUS</th>
                  <th />
                </tr>
              </thead>
              <tbody>
                {visibleSales.map((sale) => (
                  <tr key={sale.id}>
                    <td>
                      <div className="sale-reference">
                        <strong>{sale.sale_number}</strong>
                        <span>{new Date(sale.created_at).toLocaleString()}</span>
                      </div>
                    </td>
                    <td>{sale.customer_name}</td>
                    <td>{PAYMENT_LABELS[sale.payment_method]}</td>
                    <td>{money(sale.total_amount)}</td>
                    <td>{money(sale.amount_paid)}</td>
                    <td><span className={`payment-badge ${sale.payment_status}`}>{sale.payment_status.replaceAll('_', ' ')}</span></td>
                    <td className="text-end">
                      <button className="btn btn-sm btn-outline-secondary" onClick={() => setReceipt(sale)}>
                        Receipt
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
      {modalOpen && (
        <NewSaleModal
          products={products}
          customers={customers}
          onClose={() => setModalOpen(false)}
          onSubmit={submitSale}
        />
      )}
      {receipt && <SaleReceipt sale={receipt} onClose={() => setReceipt(null)} />}
    </>
  )
}

function NewSaleModal({ products, customers, onClose, onSubmit }) {
  const [customerId, setCustomerId] = useState('')
  const [paymentMethod, setPaymentMethod] = useState('cash')
  const [amountPaid, setAmountPaid] = useState('0.00')
  const [lines, setLines] = useState([{ productId: '', quantity: 1 }])
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  const total = useMemo(
    () => lines.reduce((sum, line) => {
      const product = products.find((item) => item.id === Number(line.productId))
      return sum + (product ? Number(product.selling_price) * Number(line.quantity || 0) : 0)
    }, 0),
    [lines, products],
  )

  const due = Math.max(total - Number(amountPaid || 0), 0)

  const updateLine = (index, key, value) => {
    setLines((current) => current.map((line, lineIndex) =>
      lineIndex === index ? { ...line, [key]: value } : line,
    ))
  }

  const addLine = () => setLines((current) => [...current, { productId: '', quantity: 1 }])

  const removeLine = (index) => {
    setLines((current) => current.filter((_, lineIndex) => lineIndex !== index))
  }

  const submit = async (event) => {
    event.preventDefault()
    setError('')
    const validLines = lines.filter((line) => line.productId)
    if (validLines.length === 0) {
      setError('Add at least one product.')
      return
    }
    if (validLines.some((line) => Number(line.quantity) < 1)) {
      setError('Each product quantity must be at least one.')
      return
    }
    if (paymentMethod === 'credit' && !customerId) {
      setError('Select a customer for a credit sale.')
      return
    }
    const paid = paymentMethod === 'credit' ? Number(amountPaid || 0) : total
    if (paymentMethod === 'credit' && (paid >= total || paid < 0)) {
      setError('A credit sale must have a positive balance due.')
      return
    }

    setBusy(true)
    try {
      await onSubmit({
        customer_id: customerId ? Number(customerId) : null,
        payment_method: paymentMethod,
        amount_paid: paid.toFixed(2),
        items: validLines.map((line) => ({
          product_id: Number(line.productId),
          quantity: Number(line.quantity),
        })),
      })
    } catch {
      setError('Please correct the sale details and try again.')
    } finally {
      setBusy(false)
    }
  }

  const selectableProducts = (line, lineIndex) => products.filter((product) =>
    product.id === Number(line.productId)
      || !lines.some((other, index) => index !== lineIndex && Number(other.productId) === product.id),
  )

  return (
    <div className="modal-backdrop-custom" onMouseDown={(event) => { if (event.target === event.currentTarget) onClose() }}>
      <section className="modal-card sale-modal" role="dialog" aria-modal="true" aria-labelledby="new-sale-title">
        <header>
          <div>
            <h2 id="new-sale-title">New sale</h2>
            <p>Choose products and record how the customer pays.</p>
          </div>
          <button className="btn-close" aria-label="Close" onClick={onClose} />
        </header>
        <form className="form-stack" onSubmit={submit}>
          <label className="field">
            <span>Customer <small>Optional for paid sales</small></span>
            <select className="form-select" value={customerId} onChange={(event) => setCustomerId(event.target.value)}>
              <option value="">Walk-in customer</option>
              {customers.map((customer) => (
                <option key={customer.id} value={customer.id}>{customer.full_name}</option>
              ))}
            </select>
          </label>
          <div className="sale-lines-heading">
            <span>PRODUCTS</span><span>QTY</span><span>LINE TOTAL</span><span />
          </div>
          <div className="sale-lines">
            {lines.map((line, index) => {
              const product = products.find((item) => item.id === Number(line.productId))
              return (
                <div className="sale-line" key={index}>
                  <select
                    className="form-select"
                    required
                    value={line.productId}
                    onChange={(event) => updateLine(index, 'productId', event.target.value)}
                    aria-label="Product"
                  >
                    <option value="">Choose product</option>
                    {selectableProducts(line, index).map((item) => (
                      <option key={item.id} value={item.id} disabled={item.quantity === 0}>
                        {item.name} · {money(item.selling_price)} · {item.quantity} in stock
                      </option>
                    ))}
                  </select>
                  <input
                    className="form-control sale-quantity"
                    aria-label="Quantity"
                    type="number"
                    min="1"
                    max={product?.quantity ?? undefined}
                    value={line.quantity}
                    onChange={(event) => updateLine(index, 'quantity', event.target.value)}
                    required
                  />
                  <span className="sale-line-total">{money(product ? Number(product.selling_price) * Number(line.quantity || 0) : 0)}</span>
                  <button type="button" className="remove-line" aria-label="Remove item" onClick={() => removeLine(index)} disabled={lines.length === 1}>
                    <X size={15} />
                  </button>
                </div>
              )
            })}
          </div>
          <button type="button" className="add-sale-line" onClick={addLine} disabled={products.length === 0}>
            <Plus size={15} /> Add another product
          </button>
          <div className="sale-calculation">
            <div><span>Total</span><strong>{money(total)}</strong></div>
            <div><span>Payment method</span>
              <select className="form-select" value={paymentMethod} onChange={(event) => setPaymentMethod(event.target.value)}>
                <option value="cash">Cash</option>
                <option value="mpesa_manual">M-Pesa (manual)</option>
                <option value="credit">Credit</option>
              </select>
            </div>
            {paymentMethod === 'credit' ? (
              <>
                <label className="field sale-paid-input">
                  <span>Amount received now</span>
                  <input className="form-control" type="number" min="0" max={total} step="0.01" value={amountPaid} onChange={(event) => setAmountPaid(event.target.value)} />
                </label>
                <div className="balance-due-row"><span>Customer balance added</span><strong>{money(due)}</strong></div>
              </>
            ) : (
              <div className="manual-payment-note">
                {paymentMethod === 'mpesa_manual'
                  ? 'Record the M-Pesa payment manually. No Daraja request is sent.'
                  : 'The full sale total will be recorded as received in cash.'}
              </div>
            )}
          </div>
          {error && <div className="alert alert-danger py-2 mb-0">{error}</div>}
          <div className="modal-actions">
            <button type="button" className="btn btn-light" onClick={onClose}>Cancel</button>
            <button className="btn btn-primary" disabled={busy || products.length === 0}>
              {busy ? 'Recording…' : `Complete sale · ${money(total)}`}
            </button>
          </div>
        </form>
      </section>
    </div>
  )
}

function SaleReceipt({ sale, onClose }) {
  return (
    <div className="modal-backdrop-custom" onMouseDown={(event) => { if (event.target === event.currentTarget) onClose() }}>
      <section className="modal-card receipt-card" role="dialog" aria-modal="true" aria-labelledby="receipt-title">
        <header>
          <div><div className="eyebrow">SMARTBIZ · SALES RECEIPT</div><h2 id="receipt-title">{sale.sale_number}</h2></div>
          <button className="btn-close" aria-label="Close" onClick={onClose} />
        </header>
        <div className="receipt-meta">
          <span>{new Date(sale.created_at).toLocaleString()}</span>
          <span>Customer: {sale.customer_name}</span>
          <span>Payment: {PAYMENT_LABELS[sale.payment_method]}</span>
        </div>
        <div className="receipt-lines">
          {sale.items.map((item) => (
            <div className="receipt-line" key={item.id}>
              <div><strong>{item.product_name}</strong><span>{item.product_sku} · {item.quantity} × {money(item.unit_price)}</span></div>
              <strong>{money(item.line_total)}</strong>
            </div>
          ))}
        </div>
        <div className="receipt-summary">
          <div><span>Total</span><strong>{money(sale.total_amount)}</strong></div>
          <div><span>Paid</span><strong>{money(sale.amount_paid)}</strong></div>
          <div><span>Balance due</span><strong>{money(sale.balance_due)}</strong></div>
          <div><span>Status</span><strong className={`payment-badge ${sale.payment_status}`}>{sale.payment_status.replaceAll('_', ' ')}</strong></div>
        </div>
        <div className="modal-actions"><button className="btn btn-primary" onClick={onClose}>Done</button></div>
      </section>
    </div>
  )
}

function money(value) {
  return new Intl.NumberFormat('en-KE', {
    style: 'currency',
    currency: 'KES',
    maximumFractionDigits: 2,
  }).format(Number(value) || 0)
}
