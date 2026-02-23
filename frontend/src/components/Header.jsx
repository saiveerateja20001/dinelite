import './Header.css'

function Header({ currentPage, onPageChange, cartCount }) {
  return (
    <header className="header">
      <div className="container">
        <div className="header-content">
          <div className="logo">
            <h1>🍽️ ClassyBites</h1>
            <p className="tagline">Fine Dining Ordering</p>
          </div>
          
          <nav className="nav">
            <button 
              className={`nav-button ${currentPage === 'menu' ? 'active' : ''}`}
              onClick={() => onPageChange('menu')}
            >
              Menu
            </button>
            <button 
              className={`nav-button ${currentPage === 'order' ? 'active' : ''}`}
              onClick={() => onPageChange('order')}
            >
              🛒 Cart {cartCount > 0 && `(${cartCount})`}
            </button>
            <button 
              className={`nav-button ${currentPage === 'history' ? 'active' : ''}`}
              onClick={() => onPageChange('history')}
            >
              📋 Order History
            </button>
          </nav>
        </div>
      </div>
    </header>
  )
}

export default Header
