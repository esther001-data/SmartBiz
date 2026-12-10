import { useCallback, useEffect, useState } from 'react'
import { Search, Truck } from 'lucide-react'

import { apiRequest } from '../services/api'

const PAYMENT_METHODS = [
  ['cash', 'Cash'],
  ['mpesa_manual', 'M-Pesa (manual)'],
  ['bank_transfer', 'Bank transfer'],
  ['credit', 'Credit'],
]

function money(value) {
  return new Intl.NumberFormat('en-KE', {
    style: 'currency',
    currency: 'KES',
    maximumFractionDigits: 2,
  }).format(Number(value) || 0)
}

function today() {
  const date = new Date()
  date.setMinutes(date.getMinutes() - date.getTimezoneOffset())
  return date.toISOString().slice(0, 10)
}

export default function SuppliersPage({
  products,
  onRefreshData,
  onFlash,
  onError,
}) {
  const [suppliers, setSuppliers] = useState([])
  const [purchases, setPurchases] = useState([])
  const [search, setSearch] = useState('')
  const [selectedSupplier, setSelectedSupplier] = useState('')
  const [loading, setLoading] = useState(true)
  const [editingSupplier, setEditingSupplier] = useState(null)
  const [purchaseSupplier, setPurchaseSupplier] = useState(null)
  const [busy, setBusy] = useState(false)

  const loadData = useCallback(async () => {
    try {
      const [supplierData, purchaseData] = await Promise.all([
        apiRequest('/suppliers/'),
        apiRequest('/purchases/'),
      ])
      setSuppliers(supplierData)
      setPurchases(purchaseData)
      onError('')
    } catch (error) {
      onError(error.message)
    } finally {
      setLoading(false)
    }
  }, [onError])

  useEffect(() => {
    void Promise.resolve().then(loadData)
  }, [loadData])

  useEffect(() => {
    const addSupplier = () => setEditingSupplier({})
    const addPurchase = () => setPurchaseSupplier('')
    window.addEventListener('smartbiz:add-supplier', addSupplier)
    window.addEventListener('smartbiz:add-purchase', addPurchase)
    return () => {
      window.removeEventListener('smartbiz:add-supplier', addSupplier)
      window.removeEventListener('smartbiz:add-purchase', addPurchase)
    }
  }, [])

  const visibleSuppliers = suppliers.filter((supplier) =>
    `${supplier.name} ${supplier.contact_person} ${supplier.phone} ${supplier.email}`
      .toLowerCase()
      .includes(search.trim().toLowerCase()),
  )
  const visiblePurchases = purchases.filter((purchase) =>
    !selectedSupplier || String(purchase.supplier_id) === selectedSupplier,
  )

  const saveSupplier = async (event) => {
    event.preventDefault()
    setBusy(true)
    onError('')
    const body = Object.fromEntries(new FormData(event.currentTarget).entries())
    try {
      await apiRequest(
        editingSupplier.id ? `/suppliers/${editingSupplier.id}/` : '/suppliers/',
        { method: editingSupplier.id ? 'PATCH' : 'POST', body },
      )
      setEditingSupplier(null)
      await loadData()
      onFlash(editingSupplier.id ? 'Supplier updated.' : 'Supplier registered.')
    } catch (error) {
      onError(error.message)
    } finally {
      setBusy(false)
    }
  }

  const recordPurchase = async (event) => {
    event.preventDefault()
    setBusy(true)
    onError('')
    const form = Object.fromEntries(new FormData(event.currentTarget).entries())
    try {
      await apiRequest('/purchases/', {
        method: 'POST',
        body: {
          supplier_id: Number(form.supplier_id),
          items: [{
            product_id: Number(form.product_id),
            quantity: Number(form.quantity),
            unit_cost: form.unit_cost,
          }],
          amount_paid: form.amount_paid,
          payment_method: form.payment_method,
          date: form.date,
        },
      })
      setPurchaseSupplier(null)
      await Promise.all([loadData(), onRefreshData()])
      onFlash('Purchase recorded and stock updated.')
    } catch (error) {
      onError(error.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <>
      <section className="panel-card data-panel">
        <div className="table-toolbar">
          <div><h2>Supplier directory</h2><p>{suppliers.length} registered suppliers</p></div>
          <label className="search-box">
            <Search size={16} />
            <input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Search suppliers" />
          </label>
        </div>
        {loading ? <div className="empty-state">Loading suppliers…</div> : visibleSuppliers.length === 0 ? (
          <div className="empty-state">No suppliers found. Add a supplier to start tracking purchases.</div>
        ) : (
          <div className="table-responsive">
            <table className="table align-middle smart-table">
              <thead><tr><th>SUPPLIER</th><th>CONTACT</th><th>PHONE</th><th>OUTSTANDING</th><th /></tr></thead>
              <tbody>
                {visibleSuppliers.map((supplier) => (
                  <tr key={supplier.id}>
                    <td><div className="table-product"><div className="product-initial"><Truck size={16} /></div><div><strong>{supplier.name}</strong><span>{supplier.email || supplier.address || 'Supplier'}</span></div></div></td>
                    <td>{supplier.contact_person || '—'}</td>
                    <td>{supplier.phone || '—'}</td>
                    <td>{money(supplier.outstanding_balance)}</td>
                    <td className="text-end">
                      <button className="btn btn-sm btn-outline-secondary me-1" onClick={() => setEditingSupplier(supplier)}>Edit</button>
                      <button className="btn btn-sm btn-outline-secondary me-1" onClick={() => setSelectedSupplier(String(supplier.id))}>Purchases</button>
                      <button className="btn btn-sm btn-outline-primary" onClick={() => setPurchaseSupplier(String(supplier.id))}>New purchase</button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
      <section className="panel-card data-panel mt-4">
        <div className="table-toolbar">
          <div><h2>Purchase history</h2><p>{visiblePurchases.length} purchase records</p></div>
          <select className="form-select supplier-filter" value={selectedSupplier} onChange={(event) => setSelectedSupplier(event.target.value)}>
            <option value="">All suppliers</option>
            {suppliers.map((supplier) => <option value={supplier.id} key={supplier.id}>{supplier.name}</option>)}
          </select>
        </div>
        {loading ? <div className="empty-state">Loading purchase history…</div> : visiblePurchases.length === 0 ? (
          <div className="empty-state">No purchases recorded for this supplier yet.</div>
        ) : (
          <div className="table-responsive">
            <table className="table align-middle smart-table">
              <thead><tr><th>PURCHASE</th><th>SUPPLIER</th><th>PAYMENT</th><th>DATE</th><th>TOTAL</th><th>BALANCE DUE</th></tr></thead>
              <tbody>
                {visiblePurchases.map((purchase) => (
                  <tr key={purchase.id}>
                    <td><strong>{purchase.purchase_number}</strong><span className="d-block text-muted small">{purchase.items.map((item) => `${item.product_name} × ${item.quantity}`).join(', ')}</span></td>
                    <td>{purchase.supplier_name}</td>
                    <td>{PAYMENT_METHODS.find(([key]) => key === purchase.payment_method)?.[1] ?? purchase.payment_method}</td>
                    <td>{new Date(`${purchase.date}T00:00:00`).toLocaleDateString()}</td>
                    <td>{money(purchase.total_amount)}</td>
                    <td>{money(purchase.balance_due)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
      {editingSupplier && (
        <div className="modal-backdrop-custom" onMouseDown={(event) => { if (event.target === event.currentTarget) setEditingSupplier(null) }}>
          <section className="modal-card" role="dialog" aria-modal="true" aria-labelledby="supplier-modal-title">
            <header><h2 id="supplier-modal-title">{editingSupplier.id ? 'Edit supplier' : 'Register supplier'}</h2><button className="btn-close" aria-label="Close" onClick={() => setEditingSupplier(null)} /></header>
            <form className="form-stack" onSubmit={saveSupplier}>
              <label className="field"><span>Supplier name</span><input className="form-control" name="name" defaultValue={editingSupplier.name ?? ''} required /></label>
              <div className="form-row">
                <label className="field"><span>Contact person</span><input className="form-control" name="contact_person" defaultValue={editingSupplier.contact_person ?? ''} /></label>
                <label className="field"><span>Phone</span><input className="form-control" name="phone" defaultValue={editingSupplier.phone ?? ''} /></label>
              </div>
              <div className="form-row">
                <label className="field"><span>Email</span><input className="form-control" type="email" name="email" defaultValue={editingSupplier.email ?? ''} /></label>
                <label className="field"><span>Address</span><input className="form-control" name="address" defaultValue={editingSupplier.address ?? ''} /></label>
              </div>
              <label className="field"><span>Notes</span><textarea className="form-control" name="notes" rows="2" defaultValue={editingSupplier.notes ?? ''} /></label>
              <div className="modal-actions"><button type="button" className="btn btn-light" onClick={() => setEditingSupplier(null)}>Cancel</button><button className="btn btn-primary" disabled={busy}>{busy ? 'Saving…' : 'Save supplier'}</button></div>
            </form>
          </section>
        </div>
      )}
      {purchaseSupplier !== null && (
        <PurchaseModal
          suppliers={suppliers}
          products={products}
          defaultSupplier={purchaseSupplier}
          busy={busy}
          onClose={() => setPurchaseSupplier(null)}
          onSubmit={recordPurchase}
        />
      )}
    </>
  )
}

function PurchaseModal({ suppliers, products, defaultSupplier, busy, onClose, onSubmit }) {
  const [productId, setProductId] = useState('')
  const [unitCost, setUnitCost] = useState('')
  const updateProduct = (id) => {
    setProductId(id)
    const product = products.find((item) => String(item.id) === id)
    setUnitCost(product?.buying_price ?? '')
  }

  return (
    <div className="modal-backdrop-custom" onMouseDown={(event) => { if (event.target === event.currentTarget) onClose() }}>
      <section className="modal-card" role="dialog" aria-modal="true" aria-labelledby="purchase-modal-title">
        <header><h2 id="purchase-modal-title">Record stock purchase</h2><button className="btn-close" aria-label="Close" onClick={onClose} /></header>
        <form className="form-stack" onSubmit={onSubmit}>
          <label className="field"><span>Supplier</span><select className="form-select" name="supplier_id" defaultValue={defaultSupplier} required><option value="" disabled>Select supplier</option>{suppliers.map((supplier) => <option value={supplier.id} key={supplier.id}>{supplier.name}</option>)}</select></label>
          <div className="form-row">
            <label className="field"><span>Product</span><select className="form-select" name="product_id" value={productId} onChange={(event) => updateProduct(event.target.value)} required><option value="" disabled>Select product</option>{products.map((product) => <option value={product.id} key={product.id}>{product.name} ({product.sku})</option>)}</select></label>
            <label className="field"><span>Quantity received</span><input className="form-control" type="number" name="quantity" min="1" defaultValue="1" required /></label>
          </div>
          <div className="form-row">
            <label className="field"><span>Unit cost (KES)</span><input className="form-control" type="number" name="unit_cost" min="0.01" step="0.01" value={unitCost} onChange={(event) => setUnitCost(event.target.value)} required /></label>
            <label className="field"><span>Amount paid (KES)</span><input className="form-control" type="number" name="amount_paid" min="0" step="0.01" defaultValue="0.00" required /></label>
          </div>
          <div className="form-row">
            <label className="field"><span>Payment method</span><select className="form-select" name="payment_method" defaultValue="credit">{PAYMENT_METHODS.map(([key, label]) => <option value={key} key={key}>{label}</option>)}</select></label>
            <label className="field"><span>Date</span><input className="form-control" type="date" name="date" defaultValue={today()} required /></label>
          </div>
          <div className="modal-actions"><button type="button" className="btn btn-light" onClick={onClose}>Cancel</button><button className="btn btn-primary" disabled={busy || products.length === 0 || suppliers.length === 0}>{busy ? 'Saving…' : 'Record purchase'}</button></div>
        </form>
      </section>
    </div>
  )
}
