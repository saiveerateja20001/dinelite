import { useState, useEffect } from 'react'
import MenuItem from '../components/MenuItem'
import { apiService } from '../services/api'
import './MenuPage.css'

function MenuPage({ onAddToCart }) {
  const [items, setItems] = useState([])
  const [filteredItems, setFilteredItems] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [searchTerm, setSearchTerm] = useState('')
  const [filterAvailable, setFilterAvailable] = useState(false)

  useEffect(() => {
    fetchMenuItems()
  }, [])

  const fetchMenuItems = async () => {
    try {
      setLoading(true)
      setError(null)
      const data = await apiService.getMenuItems(0, 100)
      setItems(data.items || [])
      setFilteredItems(data.items || [])
    } catch (err) {
      setError('Failed to load menu items: ' + err.message)
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    let filtered = items

    // Filter by availability
    if (filterAvailable) {
      filtered = filtered.filter(item => item.available)
    }

    // Filter by search term
    if (searchTerm) {
      const term = searchTerm.toLowerCase()
      filtered = filtered.filter(item =>
        item.name.toLowerCase().includes(term) ||
        (item.description && item.description.toLowerCase().includes(term))
      )
    }

    setFilteredItems(filtered)
  }, [searchTerm, filterAvailable, items])

  if (loading) {
    return (
      <div className="container">
        <div className="loading">
          <div className="spinner"></div>
          <p>Loading menu...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="menu-page">
      <div className="container">
        <h1 className="page-title">Our Menu</h1>

        {error && (
          <div className="error-message">
            <p>{error}</p>
            <button className="button button-primary" onClick={fetchMenuItems}>
              Retry
            </button>
          </div>
        )}

        <div className="menu-controls">
          <div className="search-box">
            <input
              type="text"
              placeholder="Search menu items..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="search-input"
            />
          </div>

          <label className="filter-checkbox">
            <input
              type="checkbox"
              checked={filterAvailable}
              onChange={(e) => setFilterAvailable(e.target.checked)}
            />
            <span>Available Only</span>
          </label>
        </div>

        {filteredItems.length === 0 ? (
          <div className="no-items">
            <p>No items found</p>
          </div>
        ) : (
          <>
            <div className="menu-grid">
              {filteredItems.map((item) => (
                <MenuItem
                  key={item.id}
                  item={item}
                  onAddToCart={onAddToCart}
                />
              ))}
            </div>
            <p className="item-count">Showing {filteredItems.length} items</p>
          </>
        )}
      </div>
    </div>
  )
}

export default MenuPage
