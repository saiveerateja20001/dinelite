import { useState } from 'react'
import { apiService } from '../services/api'
import './OrderPage.css'

function OrderPage({ cart, onRemoveFromCart, onClearCart, onOrderSuccess }) {
  const [customerName, setCustomerName] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [success, setSuccess] = useState(null)

  const calculateTotal = () => {
    return cart.reduce((sum, item) => {
      const price = typeof item.price === 'string' ? parseFloat(item.price) : item.price
      return sum + price
    }, 0)
  }

  const groupCartItems = () => {
    // Group items by menu_item_id
    const grouped = {}
    cart.forEach(item => {
      if (!grouped[item.id]) {
        grouped[item.id] = { ...item, quantity: 0 }
      }
      grouped[item.id].quantity += 1
    })
    return Object.values(grouped)
  }

  const handleSubmitOrder = async (e) => {
    e.preventDefault()

    if (!customerName.trim()) {
      setError('Please enter your name')
      return
    }

    if (cart.length === 0) {
      setError('Your cart is empty')
      return
    }

    try {
      setLoading(true)
      setError(null)

      // Prepare order items
      const items = groupCartItems().map(item => ({
        menu_item_id: item.id,
        menu_item_name: item.name,
        quantity: item.quantity,
        price_at_order: typeof item.price === 'string' ? parseFloat(item.price) : item.price
      }))

      // Create order
      const response = await apiService.createOrder({
        customer_name: customerName.trim(),
        items
      })

      setSuccess(`Order created successfully! Order ID: ${response.order_id}`)
      setCustomerName('')
      onClearCart()

      // Redirect to history after 2 seconds
      setTimeout(onOrderSuccess, 2000)
    } catch (err) {
      setError('Failed to create order: ' + err.message)
    } finally {
      setLoading(false)
    }
  }

  const groupedCart = groupCartItems()
  const total = calculateTotal()

  return (
    <div className="order-page">
      <div className="container">
        <h1 className="page-title">Shopping Cart</h1>

        <div className="order-container">
          <div className="cart-section">
            {cart.length === 0 ? (
              <div className="empty-cart">
                <p>Your cart is empty</p>
                <p className="text-muted">Add items from the menu to get started</p>
              </div>
            ) : (
              <>
                <div className="cart-items">
                  {groupedCart.map((item, index) => (
                    <div key={item.id} className="cart-item">
                      <div className="item-info">
                        <h4>{item.name}</h4>
                        <p className="item-quantity">Quantity: {item.quantity}</p>
                        <p className="item-unit-price">
                          ${typeof item.price === 'string' ? parseFloat(item.price).toFixed(2) : item.price.toFixed(2)} each
                        </p>
                      </div>
                      <div className="item-total">
                        <span className="price">
                          ${(item.quantity * (typeof item.price === 'string' ? parseFloat(item.price) : item.price)).toFixed(2)}
                        </span>
                        <button 
                          className="button button-outline button-small"
                          onClick={() => onRemoveFromCart(cart.findIndex(i => i.id === item.id))}
                        >
                          Remove
                        </button>
                      </div>
                    </div>
                  ))}
                </div>

                <div className="cart-summary">
                  <div className="summary-row">
                    <span>Subtotal:</span>
                    <span>${total.toFixed(2)}</span>
                  </div>
                  <div className="summary-row">
                    <span>Tax (10%):</span>
                    <span>${(total * 0.1).toFixed(2)}</span>
                  </div>
                  <div className="summary-row total">
                    <span>Total:</span>
                    <span>${(total * 1.1).toFixed(2)}</span>
                  </div>
                </div>
              </>
            )}
          </div>

          <div className="checkout-section">
            <h2>Checkout</h2>

            {error && (
              <div className="error-message">
                {error}
              </div>
            )}

            {success && (
              <div className="success-message">
                {success}
              </div>
            )}

            {cart.length > 0 && (
              <form onSubmit={handleSubmitOrder} className="checkout-form">
                <div className="form-group">
                  <label htmlFor="customerName">Your Name</label>
                  <input
                    id="customerName"
                    type="text"
                    value={customerName}
                    onChange={(e) => setCustomerName(e.target.value)}
                    placeholder="Enter your name"
                    disabled={loading}
                  />
                </div>

                <div className="form-group">
                  <label>Order Summary</label>
                  <div className="order-summary">
                    <p><strong>{cart.length}</strong> items in cart</p>
                    <p>Total: <strong>${(total * 1.1).toFixed(2)}</strong></p>
                  </div>
                </div>

                <button
                  type="submit"
                  className="button button-primary button-large"
                  disabled={loading}
                >
                  {loading ? 'Processing...' : 'Place Order'}
                </button>

                <button
                  type="button"
                  className="button button-outline button-large"
                  onClick={onClearCart}
                  disabled={loading}
                >
                  Clear Cart
                </button>
              </form>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

export default OrderPage
