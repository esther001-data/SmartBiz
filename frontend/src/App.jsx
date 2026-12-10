import { useCallback, useEffect, useMemo, useState } from 'react'
import {
  ArrowDownToLine,
  Boxes,
  Building2,
  ChevronDown,
  CircleUserRound,
  CircleDollarSign,
  LayoutDashboard,
  LogOut,
  PackagePlus,
  Plus,
  Search,
  ShoppingBag,
  UsersRound,
} from 'lucide-react'
import { apiRequest } from './services/api'
import SalesPage from './components/SalesPage'
import './App.css'

function messageFrom(error) {
  return error instanceof Error ? error.message : 'Something went wrong. Please try again.'
}

function App() {
  const [user, setUser] = useState(null)
  const [business, setBusiness] = useState(null)
  const [checkingSession, setCheckingSession] = useState(
    Boolean(localStorage.getItem('smartbiz.access')),
  )
  const [authError, setAuthError] = useState('')

  const loadSession = useCallback(async () => {
    try {
      const currentUser = await apiRequest('/auth/me/')
      const businesses = await apiRequest('/businesses/')
      setUser(currentUser)
      setBusiness(businesses[0] ?? null)
    } catch (error) {
      localStorage.removeItem('smartbiz.access')
      localStorage.removeItem('smartbiz.refresh')
      setAuthError(messageFrom(error))
    } finally {
      setCheckingSession(false)
    }
  }, [])

  useEffect(() => {
    if (localStorage.getItem('smartbiz.access')) {
      void Promise.resolve().then(loadSession)
    }
  }, [loadSession])

  const handleLogin = async (username, password) => {
    setAuthError('')
    try {
      const tokens = await apiRequest('/auth/login/', {
        method: 'POST',
        body: { username, password },
        authenticated: false,
      })
      localStorage.setItem('smartbiz.access', tokens.access)
      localStorage.setItem('smartbiz.refresh', tokens.refresh)
      setCheckingSession(true)
      await loadSession()
    } catch (error) {
      setAuthError(messageFrom(error))
    }
  }

  const handleRegister = async (details) => {
    setAuthError('')
    try {
      await apiRequest('/auth/register/', {
        method: 'POST',
        body: details,
        authenticated: false,
      })
      await handleLogin(details.username, details.password)
    } catch (error) {
      setAuthError(messageFrom(error))
    }
  }

  const logout = () => {
    localStorage.removeItem('smartbiz.access')
    localStorage.removeItem('smartbiz.refresh')
    setUser(null)
    setBusiness(null)
  }

  if (checkingSession) {
    return <div className="loading-screen">Loading your workspace…</div>
  }
  if (!user) {
    return (
      <AuthScreen
        error={authError}
        onLogin={handleLogin}
        onRegister={handleRegister}
      />
    )
  }
  if (!business) {
    return (
      <BusinessSetup
        onCreated={setBusiness}
        onLogout={logout}
        user={user}
      />
    )
  }
  return (
    <Workspace
      business={business}
      onLogout={logout}
      onBusinessUpdated={setBusiness}
      user={user}
    />
  )
}

function AuthScreen({ error, onLogin, onRegister }) {
  const [registering, setRegistering] = useState(false)
  const [busy, setBusy] = useState(false)
  const [formError, setFormError] = useState('')

  const submit = async (event) => {
    event.preventDefault()
    setBusy(true)
    setFormError('')
    const form = new FormData(event.currentTarget)
    const username = form.get('username').trim()
    const password = form.get('password')
    try {
      if (registering) {
        const details = {
          username,
          email: form.get('email').trim(),
          first_name: form.get('first_name').trim(),
          last_name: form.get('last_name').trim(),
          password,
        }
        if (password !== form.get('confirm_password')) {
          throw new Error('Passwords do not match.')
        }
        await onRegister(details)
      } else {
        await onLogin(username, password)
      }
    } catch (submitError) {
      setFormError(messageFrom(submitError))
    } finally {
      setBusy(false)
    }
  }

  return (
    <main className="auth-page">
      <div className="auth-brand">
        <div className="brand-mark"><Boxes size={22} /></div>
        <span>SmartBiz</span>
      </div>
      <section className="auth-card">
        <div className="eyebrow">YOUR BUSINESS, IN CONTROL</div>
        <h1>{registering ? 'Create your account' : 'Welcome back'}</h1>
        <p className="muted">
          {registering
            ? 'Start organising your day-to-day operations.'
            : 'Sign in to continue to your business workspace.'}
        </p>
        <form className="form-stack" onSubmit={submit}>
          {registering && (
            <>
              <div className="form-row">
                <Field label="First name" name="first_name" required />
                <Field label="Last name" name="last_name" required />
              </div>
              <Field label="Email address" name="email" type="email" required />
            </>
          )}
          <Field label="Username" name="username" required autoComplete="username" />
          <Field
            label="Password"
            name="password"
            type="password"
            required
            autoComplete={registering ? 'new-password' : 'current-password'}
          />
          {registering && (
            <Field label="Confirm password" name="confirm_password" type="password" required />
          )}
          {(formError || error) && (
            <div className="alert alert-danger py-2 mb-0" role="alert">
              {formError || error}
            </div>
          )}
          <button className="btn btn-primary w-100 auth-submit" disabled={busy}>
            {busy ? 'Please wait…' : registering ? 'Create account' : 'Sign in'}
          </button>
        </form>
        <p className="auth-switch">
          {registering ? 'Already have an account?' : 'New to SmartBiz?'}{' '}
          <button type="button" onClick={() => { setRegistering(!registering); setFormError('') }}>
            {registering ? 'Sign in' : 'Create an account'}
          </button>
        </p>
      </section>
      <p className="auth-footnote">Simple tools for a clearer view of your business.</p>
    </main>
  )
}

function BusinessSetup({ onCreated, onLogout, user }) {
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  const submit = async (event) => {
    event.preventDefault()
    setBusy(true)
    setError('')
    const form = new FormData(event.currentTarget)
    try {
      const business = await apiRequest('/businesses/', {
        method: 'POST',
        body: Object.fromEntries(form.entries()),
      })
      onCreated(business)
    } catch (requestError) {
      setError(messageFrom(requestError))
    } finally {
      setBusy(false)
    }
  }

  return (
    <main className="setup-page">
      <header className="setup-header">
        <Brand />
        <button className="btn btn-light btn-sm" onClick={onLogout}>
          <LogOut size={15} /> Sign out
        </button>
      </header>
      <section className="setup-card">
        <div className="setup-icon"><Building2 size={23} /></div>
        <div className="eyebrow">WELCOME, {user.first_name || user.username}</div>
        <h1>Set up your business</h1>
        <p className="muted">Add a few details to create your private business workspace.</p>
        <form className="form-stack mt-4" onSubmit={submit}>
          <Field label="Business name" name="name" required />
          <Field label="Industry" name="industry" placeholder="e.g. Retail" />
          <Field label="Business email" name="email" type="email" />
          <div className="form-row">
            <Field label="Phone number" name="phone" />
            <Field label="Physical address" name="address" />
          </div>
          <label className="field">
            <span>Description <small>Optional</small></span>
            <textarea name="description" rows="3" className="form-control" />
          </label>
          {error && <div className="alert alert-danger py-2 mb-0">{error}</div>}
          <button className="btn btn-primary auth-submit" disabled={busy}>
            {busy ? 'Creating workspace…' : 'Create business workspace'}
          </button>
        </form>
      </section>
    </main>
  )
}

function Workspace({ business, onLogout, onBusinessUpdated, user }) {
  const [activePage, setActivePage] = useState('Overview')
  const [products, setProducts] = useState([])
  const [customers, setCustomers] = useState([])
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [search, setSearch] = useState('')
  const [loading, setLoading] = useState(true)

  const loadBusinessData = useCallback(async (showSpinner = false) => {
    if (showSpinner) setLoading(true)
    try {
      const [productData, customerData] = await Promise.all([
        apiRequest('/products/'),
        apiRequest('/customers/'),
      ])
      setProducts(productData)
      setCustomers(customerData)
    } catch (requestError) {
      setError(messageFrom(requestError))
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    void Promise.resolve().then(() => loadBusinessData())
  }, [loadBusinessData])

  const refreshBusinessData = useCallback(() => loadBusinessData(true), [loadBusinessData])

  const filteredProducts = useMemo(() => {
    const query = search.trim().toLowerCase()
    if (!query) return products
    return products.filter((product) =>
      `${product.name} ${product.sku} ${product.category}`.toLowerCase().includes(query),
    )
  }, [products, search])

  const filteredCustomers = useMemo(() => {
    const query = search.trim().toLowerCase()
    if (!query) return customers
    return customers.filter((customer) =>
      `${customer.full_name} ${customer.email} ${customer.phone}`.toLowerCase().includes(query),
    )
  }, [customers, search])

  const flash = (text) => {
    setNotice(text)
    window.setTimeout(() => setNotice(''), 3500)
  }

  const nav = [
    { name: 'Overview', icon: LayoutDashboard },
    { name: 'Sales', icon: CircleDollarSign },
    { name: 'Inventory', icon: ShoppingBag },
    { name: 'Customers', icon: UsersRound },
    { name: 'Business profile', icon: Building2 },
  ]

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <Brand />
        <div className="business-switcher">
          <div className="business-avatar">{business.name.slice(0, 1).toUpperCase()}</div>
          <div className="business-switcher-copy">
            <span>WORKSPACE</span>
            <strong>{business.name}</strong>
          </div>
          <ChevronDown size={15} />
        </div>
        <div className="nav-caption">WORKSPACE</div>
        <nav className="side-nav">
          {nav.map(({ name, icon: Icon }) => (
            <button
              className={`side-link ${activePage === name ? 'active' : ''}`}
              key={name}
              onClick={() => { setActivePage(name); setSearch('') }}
            >
              <Icon size={18} strokeWidth={1.8} /> <span>{name}</span>
            </button>
          ))}
        </nav>
        <div className="sidebar-bottom">
          <div className="help-card">
            <div className="help-dot"><CircleUserRound size={17} /></div>
            <strong>Need a hand?</strong>
            <span>SmartBiz is ready to grow with your business.</span>
          </div>
          <button className="side-link logout-link" onClick={onLogout}>
            <LogOut size={18} /> <span>Sign out</span>
          </button>
        </div>
      </aside>
      <main className="main-panel">
        <header className="topbar">
          <div className="breadcrumb-label">{business.name}<span>/</span>{activePage}</div>
          <div className="topbar-user">
            <div className="user-avatar">{(user.first_name || user.username).slice(0, 1).toUpperCase()}</div>
            <div><strong>{user.first_name || user.username}</strong><span>Owner</span></div>
          </div>
        </header>
        <div className="page-content">
          <div className="page-heading">
            <div>
              <div className="eyebrow">BUSINESS WORKSPACE</div>
              <h1>{activePage === 'Overview' ? 'Good to see you' : activePage}</h1>
              <p className="muted">
                {activePage === 'Overview'
                  ? `A clear view of ${business.name}'s operations.`
                  : `Manage ${activePage.toLowerCase()} for ${business.name}.`}
              </p>
            </div>
            {activePage === 'Inventory' && (
              <button className="btn btn-primary" onClick={() => window.dispatchEvent(new Event('smartbiz:add-product'))}>
                <Plus size={17} /> Add product
              </button>
            )}
            {activePage === 'Customers' && (
              <button className="btn btn-primary" onClick={() => window.dispatchEvent(new Event('smartbiz:add-customer'))}>
                <Plus size={17} /> Add customer
              </button>
            )}
            {activePage === 'Sales' && (
              <button className="btn btn-primary" onClick={() => window.dispatchEvent(new Event('smartbiz:add-sale'))}>
                <Plus size={17} /> New sale
              </button>
            )}
          </div>
          {(error || notice) && (
            <div className={`alert ${error ? 'alert-danger' : 'alert-success'} py-2`} role="status">
              {error || notice}
            </div>
          )}
          {activePage === 'Overview' && (
            <Overview
              products={products}
              customers={customers}
              loading={loading}
              onNavigate={setActivePage}
            />
          )}
          {activePage === 'Sales' && (
            <SalesPage
              products={products}
              customers={customers}
              loadingData={loading}
              onRefreshData={refreshBusinessData}
              onFlash={flash}
              onError={setError}
            />
          )}
          {activePage === 'Inventory' && (
            <InventoryPage
              products={filteredProducts}
              search={search}
              setSearch={setSearch}
              loading={loading}
              onRefresh={refreshBusinessData}
              onFlash={flash}
              onError={setError}
            />
          )}
          {activePage === 'Customers' && (
            <CustomersPage
              customers={filteredCustomers}
              search={search}
              setSearch={setSearch}
              loading={loading}
              onRefresh={refreshBusinessData}
              onFlash={flash}
              onError={setError}
            />
          )}
          {activePage === 'Business profile' && (
            <BusinessProfile
              business={business}
              onUpdated={onBusinessUpdated}
              onFlash={flash}
              onError={setError}
            />
          )}
          <footer className="page-footer">SmartBiz <span>•</span> Keep your business moving forward.</footer>
        </div>
      </main>
    </div>
  )
}

function Overview({ products, customers, loading, onNavigate }) {
  const lowStock = products.filter((product) => product.stock_status === 'low_stock').length
  const outOfStock = products.filter((product) => product.stock_status === 'out_of_stock').length
  const inventoryValue = products.reduce((sum, product) => sum + Number(product.inventory_value), 0)
  const metrics = [
    { label: 'Products', value: products.length, note: 'In your inventory', icon: ShoppingBag },
    { label: 'Stock on hand', value: products.reduce((sum, item) => sum + item.quantity, 0), note: `${lowStock} low · ${outOfStock} out of stock`, icon: Boxes },
    { label: 'Customers', value: customers.length, note: 'Registered customers', icon: UsersRound },
    { label: 'Inventory value', value: money(inventoryValue), note: 'At recorded buying prices', icon: ArrowDownToLine },
  ]
  return (
    <>
      <div className="metric-grid">
        {metrics.map(({ label, value, note, icon: Icon }) => (
          <article className="metric-card" key={label}>
            <div className="metric-top"><span>{label}</span><div className="metric-icon"><Icon size={18} /></div></div>
            <strong>{loading ? '—' : value}</strong>
            <small>{note}</small>
          </article>
        ))}
      </div>
      <div className="overview-lower">
        <section className="panel-card quick-panel">
          <div className="panel-title">
            <div><h2>Quick actions</h2><p>Keep your records up to date.</p></div>
          </div>
          <div className="quick-actions">
            <button onClick={() => onNavigate('Inventory')}><span><PackagePlus size={19} /></span><strong>Add a product</strong><small>Update your inventory</small></button>
            <button onClick={() => onNavigate('Customers')}><span><UsersRound size={19} /></span><strong>Register a customer</strong><small>Keep customer details handy</small></button>
          </div>
        </section>
        <section className="panel-card stock-panel">
          <div className="panel-title">
            <div><h2>Stock attention</h2><p>Products that may need a restock.</p></div>
            <button className="text-button" onClick={() => onNavigate('Inventory')}>View inventory</button>
          </div>
          {loading ? <div className="empty-state">Loading your inventory…</div> : (
            <div className="attention-list">
              {products.filter((item) => item.stock_status !== 'in_stock').slice(0, 4).map((product) => (
                <div className="attention-row" key={product.id}>
                  <div className="product-initial">{product.name.slice(0, 1).toUpperCase()}</div>
                  <div className="attention-name"><strong>{product.name}</strong><span>{product.sku}</span></div>
                  <span className={`stock-badge ${product.stock_status}`}>{product.quantity === 0 ? 'Out of stock' : `${product.quantity} left`}</span>
                </div>
              ))}
              {products.every((item) => item.stock_status === 'in_stock') && (
                <div className="empty-state">{products.length ? 'All products are above their minimum stock levels.' : 'Add your first product to start tracking stock.'}</div>
              )}
            </div>
          )}
        </section>
      </div>
    </>
  )
}

function InventoryPage({ products, search, setSearch, loading, onRefresh, onFlash, onError }) {
  const [editing, setEditing] = useState(null)
  const [modalOpen, setModalOpen] = useState(false)
  const [busy, setBusy] = useState(false)

  useEffect(() => {
    const open = () => { setEditing(null); setModalOpen(true) }
    window.addEventListener('smartbiz:add-product', open)
    return () => window.removeEventListener('smartbiz:add-product', open)
  }, [])

  const openEdit = (product) => {
    setEditing(product)
    setModalOpen(true)
  }

  const saveProduct = async (event) => {
    event.preventDefault()
    setBusy(true)
    onError('')
    const form = new FormData(event.currentTarget)
    const data = Object.fromEntries(form.entries())
    data.quantity = Number(data.quantity)
    data.minimum_stock = Number(data.minimum_stock)
    try {
      await apiRequest(editing ? `/products/${editing.id}/` : '/products/', {
        method: editing ? 'PATCH' : 'POST',
        body: data,
      })
      setModalOpen(false)
      await onRefresh()
      onFlash(editing ? 'Product updated.' : 'Product added to inventory.')
    } catch (error) {
      onError(messageFrom(error))
    } finally {
      setBusy(false)
    }
  }

  const deleteProduct = async (product) => {
    if (!window.confirm(`Delete ${product.name}? Its stock movement history will remain.`)) return
    try {
      await apiRequest(`/products/${product.id}/`, { method: 'DELETE' })
      await onRefresh()
      onFlash('Product deleted.')
    } catch (error) {
      onError(messageFrom(error))
    }
  }

  return (
    <>
      <section className="panel-card data-panel">
        <div className="table-toolbar">
          <div><h2>Product list</h2><p>{products.length} matching products</p></div>
          <SearchBox value={search} onChange={setSearch} placeholder="Search name, SKU or category" />
        </div>
        {loading ? <div className="empty-state">Loading products…</div> : products.length === 0 ? (
          <div className="empty-state">No products found. Add a product to get started.</div>
        ) : (
          <div className="table-responsive">
            <table className="table align-middle smart-table">
              <thead><tr><th>PRODUCT</th><th>CATEGORY</th><th>SELLING PRICE</th><th>QUANTITY</th><th>STATUS</th><th /></tr></thead>
              <tbody>
                {products.map((product) => (
                  <tr key={product.id}>
                    <td><div className="table-product"><div className="product-initial">{product.name.slice(0, 1).toUpperCase()}</div><div><strong>{product.name}</strong><span>{product.sku}</span></div></div></td>
                    <td>{product.category || '—'}</td>
                    <td>{money(product.selling_price)}</td>
                    <td>{product.quantity} <span className="text-muted small">/ min {product.minimum_stock}</span></td>
                    <td><span className={`stock-badge ${product.stock_status}`}>{product.stock_status.replaceAll('_', ' ')}</span></td>
                    <td className="text-end"><button className="btn btn-sm btn-outline-secondary me-1" onClick={() => openEdit(product)}>Edit</button><button className="btn btn-sm btn-outline-danger" onClick={() => deleteProduct(product)}>Delete</button></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
      {modalOpen && (
        <Modal title={editing ? 'Edit product' : 'Add product'} onClose={() => setModalOpen(false)}>
          <form className="form-stack" onSubmit={saveProduct}>
            <Field label="Product name" name="name" defaultValue={editing?.name ?? ''} required />
            <div className="form-row">
              <Field label="Product code / SKU" name="sku" defaultValue={editing?.sku ?? ''} required />
              <Field label="Category" name="category" defaultValue={editing?.category ?? ''} />
            </div>
            <div className="form-row">
              <Field label="Buying price (KES)" name="buying_price" type="number" step="0.01" min="0" defaultValue={editing?.buying_price ?? ''} required />
              <Field label="Selling price (KES)" name="selling_price" type="number" step="0.01" min="0" defaultValue={editing?.selling_price ?? ''} required />
            </div>
            <div className="form-row">
              <Field label="Available quantity" name="quantity" type="number" min="0" defaultValue={editing?.quantity ?? 0} required />
              <Field label="Minimum stock level" name="minimum_stock" type="number" min="0" defaultValue={editing?.minimum_stock ?? 0} required />
            </div>
            <label className="field"><span>Description <small>Optional</small></span><textarea name="description" rows="2" className="form-control" defaultValue={editing?.description ?? ''} /></label>
            <div className="modal-actions"><button type="button" className="btn btn-light" onClick={() => setModalOpen(false)}>Cancel</button><button className="btn btn-primary" disabled={busy}>{busy ? 'Saving…' : 'Save product'}</button></div>
          </form>
        </Modal>
      )}
    </>
  )
}

function CustomersPage({ customers, search, setSearch, loading, onRefresh, onFlash, onError }) {
  const [modalOpen, setModalOpen] = useState(false)
  const [busy, setBusy] = useState(false)

  useEffect(() => {
    const open = () => setModalOpen(true)
    window.addEventListener('smartbiz:add-customer', open)
    return () => window.removeEventListener('smartbiz:add-customer', open)
  }, [])

  const addCustomer = async (event) => {
    event.preventDefault()
    setBusy(true)
    onError('')
    const form = new FormData(event.currentTarget)
    try {
      await apiRequest('/customers/', {
        method: 'POST',
        body: Object.fromEntries(form.entries()),
      })
      setModalOpen(false)
      await onRefresh()
      onFlash('Customer registered.')
    } catch (error) {
      onError(messageFrom(error))
    } finally {
      setBusy(false)
    }
  }

  return (
    <>
      <section className="panel-card data-panel">
        <div className="table-toolbar">
          <div><h2>Customer directory</h2><p>{customers.length} customers</p></div>
          <SearchBox value={search} onChange={setSearch} placeholder="Search customers" />
        </div>
        {loading ? <div className="empty-state">Loading customers…</div> : customers.length === 0 ? (
          <div className="empty-state">No customers yet. Add a customer to get started.</div>
        ) : (
          <div className="table-responsive">
            <table className="table align-middle smart-table">
              <thead><tr><th>CUSTOMER</th><th>PHONE</th><th>EMAIL</th><th>OUTSTANDING BALANCE</th><th>REGISTERED</th></tr></thead>
              <tbody>{customers.map((customer) => (
                <tr key={customer.id}>
                  <td><div className="table-product"><div className="product-initial customer-initial">{customer.full_name.slice(0, 1).toUpperCase()}</div><div><strong>{customer.full_name}</strong><span>Customer</span></div></div></td>
                  <td>{customer.phone || '—'}</td><td>{customer.email || '—'}</td><td>{money(customer.outstanding_balance)}</td>
                  <td>{new Date(customer.created_at).toLocaleDateString()}</td>
                </tr>
              ))}</tbody>
            </table>
          </div>
        )}
      </section>
      {modalOpen && (
        <Modal title="Register customer" onClose={() => setModalOpen(false)}>
          <form className="form-stack" onSubmit={addCustomer}>
            <Field label="Full name" name="full_name" required />
            <div className="form-row"><Field label="Phone number" name="phone" /><Field label="Email address" name="email" type="email" /></div>
            <Field label="Address" name="address" />
            <div className="modal-actions"><button type="button" className="btn btn-light" onClick={() => setModalOpen(false)}>Cancel</button><button className="btn btn-primary" disabled={busy}>{busy ? 'Saving…' : 'Register customer'}</button></div>
          </form>
        </Modal>
      )}
    </>
  )
}

function BusinessProfile({ business, onUpdated, onFlash, onError }) {
  const [busy, setBusy] = useState(false)
  const submit = async (event) => {
    event.preventDefault()
    setBusy(true)
    onError('')
    const form = new FormData(event.currentTarget)
    try {
      const updated = await apiRequest(`/businesses/${business.id}/`, {
        method: 'PATCH',
        body: Object.fromEntries(form.entries()),
      })
      onUpdated(updated)
      onFlash('Business profile updated.')
    } catch (error) {
      onError(messageFrom(error))
    } finally {
      setBusy(false)
    }
  }
  return (
    <section className="panel-card profile-panel">
      <div className="panel-title"><div><h2>Business details</h2><p>Update information for your workspace.</p></div></div>
      <form className="form-stack profile-form" onSubmit={submit}>
        <Field label="Business name" name="name" defaultValue={business.name} required />
        <div className="form-row"><Field label="Industry" name="industry" defaultValue={business.industry} /><Field label="Business email" name="email" type="email" defaultValue={business.email} /></div>
        <div className="form-row"><Field label="Phone number" name="phone" defaultValue={business.phone} /><Field label="Physical address" name="address" defaultValue={business.address} /></div>
        <Field label="Description" name="description" defaultValue={business.description} />
        <div><button className="btn btn-primary" disabled={busy}>{busy ? 'Saving…' : 'Save changes'}</button></div>
      </form>
    </section>
  )
}

function SearchBox({ value, onChange, placeholder }) {
  return <label className="search-box"><Search size={16} /><input value={value} onChange={(event) => onChange(event.target.value)} placeholder={placeholder} /></label>
}

function Field({ label, name, type = 'text', ...props }) {
  return (
    <label className="field">
      <span>{label}</span>
      <input className="form-control" name={name} type={type} {...props} />
    </label>
  )
}

function Modal({ title, onClose, children }) {
  return (
    <div className="modal-backdrop-custom" onMouseDown={(event) => { if (event.target === event.currentTarget) onClose() }}>
      <section className="modal-card" role="dialog" aria-modal="true" aria-labelledby="modal-title">
        <header><h2 id="modal-title">{title}</h2><button className="btn-close" aria-label="Close" onClick={onClose} /></header>
        {children}
      </section>
    </div>
  )
}

function Brand() {
  return <div className="brand-lockup"><div className="brand-mark"><Boxes size={19} /></div><span>SmartBiz</span></div>
}

function money(value) {
  return new Intl.NumberFormat('en-KE', {
    style: 'currency',
    currency: 'KES',
    maximumFractionDigits: 2,
  }).format(Number(value) || 0)
}

export default App
