/**
 * API Service - Handles all API communication with backend services
 */

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:80';

class APIService {
  constructor() {
    this.baseURL = API_BASE_URL;
    this.timeout = 10000; // 10 seconds
  }

  /**
   * Make a fetch request with timeout
   */
  async request(endpoint, options = {}) {
    const url = `${this.baseURL}${endpoint}`;
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), this.timeout);

    try {
      const response = await fetch(url, {
        ...options,
        signal: controller.signal,
        headers: {
          'Content-Type': 'application/json',
          ...options.headers,
        },
      });

      clearTimeout(timeoutId);

      if (!response.ok) {
        const error = await response.json().catch(() => ({}));
        throw new Error(error.detail || `HTTP ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      clearTimeout(timeoutId);
      throw new Error(error.message || 'Network request failed');
    }
  }

  /**
   * Menu Service APIs
   */
  async getMenuItems(skip = 0, limit = 10, filters = {}) {
    const params = new URLSearchParams({
      skip,
      limit,
      ...filters,
    });
    return this.request(`/api/menu/items?${params}`);
  }

  async getMenuItemById(itemId) {
    return this.request(`/api/menu/items/${itemId}`);
  }

  async searchMenuItems(query, skip = 0, limit = 10) {
    const params = new URLSearchParams({ query, skip, limit });
    return this.request(`/api/menu/search?${params}`);
  }

  async getAvailableItems(skip = 0, limit = 10) {
    const params = new URLSearchParams({ skip, limit });
    return this.request(`/api/menu/available?${params}`);
  }

  /**
   * Order Service APIs
   */
  async createOrder(orderData) {
    return this.request('/api/orders/', {
      method: 'POST',
      body: JSON.stringify(orderData),
    });
  }

  async getOrders(skip = 0, limit = 10, filters = {}) {
    const params = new URLSearchParams({
      skip,
      limit,
      ...filters,
    });
    return this.request(`/api/orders/?${params}`);
  }

  async getOrderById(orderId) {
    return this.request(`/api/orders/${orderId}`);
  }

  async updateOrder(orderId, updateData) {
    return this.request(`/api/orders/${orderId}`, {
      method: 'PUT',
      body: JSON.stringify(updateData),
    });
  }

  async cancelOrder(orderId) {
    return this.request(`/api/orders/${orderId}`, {
      method: 'DELETE',
    });
  }

  async getCustomerOrders(customerName, skip = 0, limit = 10) {
    const params = new URLSearchParams({ skip, limit });
    return this.request(`/api/orders/customer/${encodeURIComponent(customerName)}?${params}`);
  }

  async getOrdersByStatus(status, skip = 0, limit = 10) {
    const params = new URLSearchParams({ skip, limit });
    return this.request(`/api/orders/status/${status}?${params}`);
  }

  /**
   * Health Check
   */
  async healthCheck() {
    try {
      const response = await this.request('/health');
      return response.status === 'healthy';
    } catch {
      return false;
    }
  }
}

export const apiService = new APIService();
