import { useState, useEffect } from 'react'
import Header from './components/Header'
import MenuPage from './pages/MenuPage'
import OrderPage from './pages/OrderPage'
import OrderHistoryPage from './pages/OrderHistoryPage'
import './styles/App.css'

function App() {
  const [currentPage, setCurrentPage] = useState('menu')
  const [cart, setCart] = useState([])
  const [notification, setNotification] = useState(null)

  useEffect(() => {
    // Auto-hide notifications after 5 seconds
    if (notification) {
      const timer = setTimeout(() => setNotification(null), 5000)
      return () => clearTimeout(timer)
    }
  }, [notification])

  const showNotification = (message, type = 'success') => {
    setNotification({ message, type })
  }

  const addToCart = (item) => {
    setCart([...cart, item])
    showNotification(`${item.name} added to cart!`)
  }

  const removeFromCart = (index) => {
    const item = cart[index]
    setCart(cart.filter((_, i) => i !== index))
    showNotification(`${item.name} removed from cart`)
  }

  const clearCart = () => {
    setCart([])
    showNotification('Cart cleared')
  }

  const handlePageChange = (page) => {
    setCurrentPage(page)
  }

  const renderPage = () => {
    switch (currentPage) {
      case 'menu':
        return <MenuPage onAddToCart={addToCart} />
      case 'order':
        return <OrderPage cart={cart} onRemoveFromCart={removeFromCart} onClearCart={clearCart} onOrderSuccess={() => handlePageChange('history')} />
      case 'history':
        return <OrderHistoryPage />
      default:
        return <MenuPage onAddToCart={addToCart} />
    }
  }

  return (
    <div className="app">
      <Header 
        currentPage={currentPage} 
        onPageChange={handlePageChange}
        cartCount={cart.length}
      />
      
      {notification && (
        <div className={`notification notification-${notification.type}`}>
          {notification.message}
        </div>
      )}
      
      <main className="main-content">
        {renderPage()}
      </main>
    </div>
  )
}

export default App
