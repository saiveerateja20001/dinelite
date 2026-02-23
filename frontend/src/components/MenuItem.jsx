import './MenuItem.css'

function MenuItem({ item, onAddToCart }) {
  const handleClick = () => {
    if (item.available) {
      onAddToCart(item)
    }
  }

  return (
    <div className="menu-item card">
      <div className="item-header">
        <h3 className="item-name">{item.name}</h3>
        <span className={`item-price ${ item.available ? 'available' : 'unavailable'}`}>
          ${typeof item.price === 'string' ? parseFloat(item.price).toFixed(2) : item.price.toFixed(2)}
        </span>
      </div>

      {item.description && (
        <p className="item-description">{item.description}</p>
      )}

      <div className="item-footer">
        <span className={`availability-badge ${item.available ? 'available' : 'unavailable'}`}>
          {item.available ? '✓ Available' : '✗ Unavailable'}
        </span>
        
        <button 
          className={`button ${item.available ? 'button-primary' : 'button-disabled'}`}
          onClick={handleClick}
          disabled={!item.available}
        >
          {item.available ? 'Add to Cart' : 'Out of Stock'}
        </button>
      </div>
    </div>
  )
}

export default MenuItem
