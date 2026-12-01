import { Component, OnInit, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';
import { ProductService } from './services/product';
import { Product } from './models/product';

type CatalogRecord = { name: string; category: string; imageUrl?: string };
type DisplayProduct = Product & { category: string; image: string };
type CartLine = { product: DisplayProduct; quantity: number };
type Customer = { id: number; name: string; email: string };
type OrderSummary = { orderId: number; userId: number; status: string; totalAmount: number; createdAt: string; items: unknown[] };
type SuggestedProduct = { productId: number; productName?: string; distance?: number };
type SortMode = 'featured' | 'priceLow' | 'priceHigh' | 'name' | 'stock';
type Page = 'shop' | 'favorites' | 'orders';

@Component({
  selector: 'app-root', standalone: true, imports: [CommonModule, FormsModule],
  templateUrl: './app.html', styleUrl: './app.scss'
})
export class App implements OnInit {
  private http = inject(HttpClient);
  private productsApi = inject(ProductService);
  products: DisplayProduct[] = [];
  customers: Customer[] = [];
  orders: OrderSummary[] = [];
  cart: CartLine[] = [];
  similar: DisplayProduct[] = [];
  personalized: DisplayProduct[] = [];
  selectedProduct: DisplayProduct | null = null;
  selectedUserId: number | null = null;
  page: Page = 'shop';
  searchText = '';
  category = 'All';
  sort: SortMode = 'featured';
  minPrice: number | null = null;
  maxPrice: number | null = null;
  inStockOnly = false;
  loading = true;
  working = false;
  similarLoading = false;
  recommendationLoading = false;
  errorMessage = '';
  message = '';
  similarMessage = '';
  recommendationMessage = '';
  lastOrder: OrderSummary | null = null;
  private metadata = new Map<string, CatalogRecord>();
  private imageMap: Record<string, string> = {
    'Audio': '01-audio.svg', 'Laptops & Tablets': '02-laptops-tablets.svg',
    'Keyboards & Mice': '03-keyboards-mice.svg', 'Phones & Accessories': '04-phones-accessories.svg',
    'Cameras': '05-cameras.svg', 'Gaming': '06-gaming.svg', 'Smart Home': '07-smart-home.svg',
    'Fitness & Wearables': '08-fitness-wearables.svg'
  };

  ngOnInit(): void {
    // Load products immediately. Metadata and customer requests must never block the store.
    this.loadProducts();
    this.http.get<CatalogRecord[]>('/demo-products.json').subscribe({
      next: rows => {
        if (!Array.isArray(rows)) return;
        rows.forEach(row => {
          if (row?.name) this.metadata.set(row.name.trim().toLowerCase(), row);
        });
        this.products = this.products.map(p => this.decorate(p));
      },
      error: () => console.info('Optional category metadata unavailable; using product names.')
    });
    this.http.get<Customer[]>('/api/users').subscribe({
      next: rows => {
        this.customers = Array.isArray(rows) ? rows : [];
        if (this.customers.length && this.selectedUserId === null) this.selectedUserId = this.customers[0].id;
      },
      error: () => { this.customers = []; }
    });
  }

  loadProducts(): void {
    this.loading = true;
    this.productsApi.getProducts().subscribe({
      next: rows => {
        this.products = (Array.isArray(rows) ? rows : []).map(p => this.decorate(p));
        this.loading = false;
      },
      error: err => {
        console.error('Product API failed', err);
        this.errorMessage = 'Products could not be loaded. Please refresh the page.';
        this.loading = false;
      }
    });
  }

  private decorate(p: Product): DisplayProduct {
    const meta = this.metadata.get((p.name || '').trim().toLowerCase());
    const category = meta?.category || this.guessCategory(p.name || '');
    const filename = this.imageMap[category] || '01-audio.svg';
    return { ...p, category, image: '/product-images/' + filename };
  }

  private guessCategory(name: string): string {
    const n = name.toLowerCase();
    if (/headphone|earbud|speaker|audio|microphone/.test(n)) return 'Audio';
    if (/laptop|tablet|notebook|ipad/.test(n)) return 'Laptops & Tablets';
    if (/keyboard|mouse|trackpad/.test(n)) return 'Keyboards & Mice';
    if (/phone|charger|cable|power bank|case/.test(n)) return 'Phones & Accessories';
    if (/camera|lens|tripod/.test(n)) return 'Cameras';
    if (/gaming|gamepad|controller|console/.test(n)) return 'Gaming';
    if (/smart home|smart bulb|smart plug|thermostat/.test(n)) return 'Smart Home';
    if (/fitness|watch|wearable|tracker/.test(n)) return 'Fitness & Wearables';
    return 'Other';
  }

  get categories(): string[] {
    return ['All', ...Array.from(new Set(this.products.map(p => p.category))).sort()];
  }
  get filteredProducts(): DisplayProduct[] {
    const q = this.searchText.trim().toLowerCase();
    const low = this.minPrice === null || this.minPrice === undefined || this.minPrice < 0 ? 0 : Number(this.minPrice);
    const high = this.maxPrice === null || this.maxPrice === undefined || this.maxPrice < 0 ? Infinity : Number(this.maxPrice);
    const rows = this.products.filter(p => {
      const price = Number(p.price);
      return (this.category === 'All' || p.category === this.category) &&
        (!q || `${p.name} ${p.description || ''} ${p.category}`.toLowerCase().includes(q)) &&
        price >= low && price <= high && (!this.inStockOnly || p.stockQuantity > 0);
    });
    switch (this.sort) {
      case 'priceLow': return rows.sort((a,b) => Number(a.price) - Number(b.price));
      case 'priceHigh': return rows.sort((a,b) => Number(b.price) - Number(a.price));
      case 'name': return rows.sort((a,b) => a.name.localeCompare(b.name));
      case 'stock': return rows.sort((a,b) => b.stockQuantity - a.stockQuantity);
      default: return rows.sort((a,b) => a.id - b.id);
    }
  }
  resetFilters(): void {
    this.searchText = ''; this.category = 'All'; this.sort = 'featured';
    this.minPrice = null; this.maxPrice = null; this.inStockOnly = false;
  }
  get cartCount(): number { return this.cart.reduce((sum,l) => sum + l.quantity, 0); }
  get cartTotal(): number { return this.cart.reduce((sum,l) => sum + Number(l.product.price) * l.quantity, 0); }
  get selectedCustomerName(): string {
    return this.customers.find(c => c.id === this.selectedUserId)?.name || 'Select a customer';
  }
  showPage(page: Page): void {
    this.page = page; this.errorMessage = '';
    if (page === 'orders') this.loadOrders();
    if (page === 'favorites') this.loadPersonalized();
  }
  addToCart(p: DisplayProduct): void {
    const line = this.cart.find(l => l.product.id === p.id);
    const current = line?.quantity || 0;
    if (current >= p.stockQuantity) { this.errorMessage = 'No more stock available for this product.'; return; }
    if (line) line.quantity++; else this.cart.push({ product: p, quantity: 1 });
    this.message = `${p.name} added to your cart`;
    this.errorMessage = '';
  }
  changeQuantity(id: number, delta: number): void {
    const line = this.cart.find(l => l.product.id === id);
    if (!line) return;
    line.quantity = Math.max(0, Math.min(line.product.stockQuantity, line.quantity + delta));
    this.cart = this.cart.filter(l => l.quantity > 0);
  }
  removeFromCart(id: number): void { this.cart = this.cart.filter(l => l.product.id !== id); }
  openSimilar(p: DisplayProduct): void {
    this.selectedProduct = p; this.similar = []; this.similarLoading = true; this.similarMessage = '';
    this.http.get<SuggestedProduct[]>(`/api/vector/products/${p.id}/similar?limit=6`).subscribe({
      next: rows => {
        const ids = new Set((Array.isArray(rows) ? rows : []).map(r => Number(r.productId)));
        this.similar = this.products.filter(item => ids.has(item.id) && item.id !== p.id).slice(0,6);
        this.similarLoading = false;
        if (!this.similar.length) this.similarMessage = 'No related products found for this item.';
      },
      error: () => { this.similarLoading = false; this.similarMessage = 'Related products are temporarily unavailable.'; }
    });
  }
  closeSimilar(): void { this.selectedProduct = null; }
  loadPersonalized(): void {
    this.personalized = [];
    if (this.selectedUserId === null) { this.recommendationMessage = 'Select a customer to see suggestions.'; return; }
    this.recommendationLoading = true; this.recommendationMessage = '';
    this.http.get<SuggestedProduct[]>(`/api/recommendations/users/${this.selectedUserId}?limit=8`).subscribe({
      next: rows => {
        const ids = new Set((Array.isArray(rows) ? rows : []).map(r => Number(r.productId)));
        this.personalized = this.products.filter(p => ids.has(p.id));
        this.recommendationLoading = false;
        if (!this.personalized.length) this.recommendationMessage = 'No suggestions yet. Place an order for this customer, then try again.';
      },
      error: () => { this.recommendationLoading = false; this.recommendationMessage = 'Suggestions are not available for this customer yet.'; }
    });
  }
  checkout(): void {
    if (this.selectedUserId === null) { this.errorMessage = 'Please select a customer before checkout.'; return; }
    if (!this.cart.length || this.working) return;
    this.working = true; this.errorMessage = ''; this.message = '';
    const payload = { userId: this.selectedUserId, items: this.cart.map(l => ({ productId: l.product.id, quantity: l.quantity })) };
    this.http.post<OrderSummary>('/api/orders', payload).subscribe({
      next: order => {
        this.lastOrder = order; this.cart = []; this.working = false;
        this.message = `Order #${order.orderId} placed successfully!`;
        this.loadProducts(); this.showPage('orders');
      },
      error: err => {
        this.working = false;
        this.errorMessage = typeof err?.error === 'string' ? err.error : (err?.error?.message || 'Checkout failed. Please check your customer and stock.');
      }
    });
  }
  loadOrders(): void {
    this.http.get<OrderSummary[]>('/api/orders').subscribe({
      next: rows => { this.orders = (Array.isArray(rows) ? rows : []).sort((a,b) => b.orderId - a.orderId); },
      error: () => { this.errorMessage = 'Order history is temporarily unavailable.'; }
    });
  }
}
