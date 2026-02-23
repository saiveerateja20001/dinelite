import { useState, useEffect } from 'react'
import { apiService } from '../services/api'
import './OrderHistoryPage.css'

function OrderHistoryPage() {
  const [orders, setOrders] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [statusFilter, setStatusFilter] = useState('')
  const [expandedOrder, setExpandedOrder] = useState(null)

  useEffect(() => {
    fetchOrders()
  }, [])

  const fetchOrders = async () => {
    try {
      setLoading(true)
      setError(null)
      const data = await apiService.getOrders(0, 100)
      // Sort orders by most recent first
      const sorted = (data.orders || []).sort((a, b) => 
        new Date(b.created_at) - new Date(a.created_at)
      )
      setOrders(sorted)
    } catch (err) {
      setError('Failed to load orders: ' + err.message)
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const filteredOrders = statusFilter 
    ? orders.filter(order => order.status === statusFilter)
    : orders

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleString()
  }

  const getStatusColor = (status) => {
    switch (status) {
      case 'pending':
        return '#f39c12'
      case 'confirmed':
        return '#3498db'
      case 'processing':
        return '#9b59b6'
      case 'completed':
        return '#27ae60'
      case 'cancelled':
        return '#e74c3c'
      default:
        return '#95a5a6'
    }
  }

  const handleCancelOrder = async (orderId) => {
    if (window.confirm('Are you sure you want to cancel this order?')) {
      try {
        await apiService.cancelOrder(orderId)
        fetchOrders()
      } catch (err) {
        setError('Failed to cancel order: ' + err.message)
      }
    }
  }

  if (loading) {
    return (
      <div className="container">
        <div className="loading">
          <div className="spinner"></div>
          <p>Loading orders...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="order-history-page">
      <div className="container">
        <h1 className="page-title">Order History</h1>

        {error && (
          <div className="error-message">
            <p>{error}</p>
            <button className="button button-primary" onClick={fetchOrders}>
              Retry
            </button>
          </div>
        )}

        {orders.length > 0 && (
          <div className="filters">
            <label className="filter-label">
              Filter by Status:
              <select 
                value={statusFilter} 
                onChange={(e) => setStatusFilter(e.target.value)}
                className="filter-select"
              >
                <option value="">All Orders</option>
                <option value="pending">Pending</option>
                <option value="confirmed">Confirmed</option>
                <option value="processing">Processing</option>
                <option value="completed">Completed</option>
                <option value="cancelled">Cancelled</option>
              </select>
            </label>
          </div>
        )}

        {filteredOrders.length === 0 ? (
          <div className="no-orders">
            <p>No orders found</p>
          </div>
        ) : (
          <div className="orders-list">
            {filteredOrders.map((order) => (
              <div key={order.id} className="order-card">
                <div 
                  className="order-header"
                  onClick={() => setExpandedOrder(expandedOrder === order.id ? null : order.id)}
                >
                  <div className="order-info">
                    <h3 className="order-number">{order.order_id}</h3>
                    <p className="order-customer">{order.customer_name}</p>
                    <p className="order-date">{formatDate(order.created_at)}</p>
                  </div>

                  <div className="order-details">
                    <span 
                      className="status-badge"
                      style={{ backgroundColor: getStatusColor(order.status) }}
                    >
                      {order.status.charAt(0).toUpperCase() + order.status.slice(1)}
                    </span>
                    <span className="order-total">
                      ${typeof order.total_price === 'string' ? parseFloat(order.total_price).toFixed(2) : order.total_price.toFixed(2)}
                    </span>
                    <span className="expand-icon">
                      {expandedOrder === order.id ? '▼' : '▶'}
                    </span>
                  </div>
                </div>

                {expandedOrder === order.id && (
                  <div className="order-items">
                    <h4>Items:</h4>
                    <div className="items-list">
                      {order.items.map((item, index) => (
                        <div key={index} className="order-item-detail">
                          <div>
                            <p className="item-name">{item.menu_item_name}</p>
                            <p className="item-qty">Qty: {item.quantity}</p>
                          </div>
                          <p className="item-price">
                            ${typeof item.price_at_order === 'string' ? parseFloat(item.price_at_order).toFixed(2) : item.price_at_order.toFixed(2)} each
                          </p>
                        </div>
                      ))}
                    </div>

                    <div className="order-actions">
                      {order.status === 'pending' && (
                        <button 
                          className="button button-outline"
                          onClick={() => handleCancelOrder(order.order_id)}
                        >
                          Cancel Order
                        </button>
                      )}
                      <p className="order-note">
                        Order placed on {new Date(order.created_at).toLocaleDateString()}
                      </p>
                    </div>
                  </div>
                )}
              </div>
            ))}<br/>
            <p className="order-count">Showing {filteredOrders.length} orders</p>
          </div>
        )}
      </div>
    </div>
  )
}

export default OrderHistoryPage
