import { Component, OnInit, OnDestroy, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';
import { timeout } from 'rxjs';
import { ProductService } from './services/product';
import { Product } from './models/product';

type CatalogRecord = { name: string; category: string; imageUrl?: string };
type DisplayProduct = Product & { category: string; image: string };
type CartLine = { product: DisplayProduct; quantity: number };
type Customer = { id: number; name: string; email: string };
type OrderSummary = { orderId: number; userId: number; status: string; totalAmount: number; createdAt: string; items: unknown[] };
type SuggestedProduct = { productId: number; productName?: string; distance?: number };
type SortMode = 'featured' | 'priceLow' | 'priceHigh' | 'name' | 'stock';
type Page = 'shop' | 'favorites' | 'orders' | 'assistant';
type AssistantResult = { productId: number; productName: string; description: string; price: number; stockQuantity: number; distance: number; clusterName: string | null; reason: string };

@Component({
  selector: 'app-root', standalone: true, imports: [CommonModule, FormsModule],
  templateUrl: './app.html', styleUrl: './app.scss'
})
export class App implements OnInit, OnDestroy {
  assistantQuery = '';
  assistantBudget: number | null = null;
  assistantLimit = 6;
  readonly assistantLoading = signal(false);
  readonly assistantResults = signal<AssistantResult[]>([]);
  readonly assistantError = signal('');
  readonly assistantSearched = signal(false);
  private assistantRequest?: import('rxjs').Subscription;

  searchAssistant(): void {
    const query = this.assistantQuery.trim();
    if (!query || this.assistantLoading()) return;
    const budget = this.assistantBudget;
    if (budget !== null && (!Number.isFinite(budget) || budget < 0)) {
      this.assistantError.set('Enter a valid maximum budget.');
      return;
    }
    this.assistantLoading.set(true);
    this.assistantError.set('');
    this.assistantResults.set([]);
    this.assistantSearched.set(true);
    this.assistantRequest = this.http.post<AssistantResult[]>('/api/assistant/search', {
      query, maxBudget: budget, limit: Number(this.assistantLimit)
    }).pipe(timeout(60000)).subscribe({
      next: rows => {
        this.assistantResults.set(Array.isArray(rows) ? rows : []);
        this.assistantLoading.set(false);
      },
      error: err => {
        console.error('Shopping assistant request failed', err);
        this.assistantError.set('Unable to find products right now. Please try again.');
        this.assistantLoading.set(false);
      }
    });
  }

  assistantProduct(row: AssistantResult): DisplayProduct {
    return this.decorate({ id: row.productId, name: row.productName,
      description: row.description, price: row.price, stockQuantity: row.stockQuantity } as Product);
  }

  private http = inject(HttpClient);
  private productsApi = inject(ProductService);
  products: DisplayProduct[] = [];
  customers: Customer[] = [];
  orders: OrderSummary[] = [];
  cart: CartLine[] = [];
  similar: DisplayProduct[] = [];
  personalized: DisplayProduct[] = [];
  selectedProduct: DisplayProduct | null = null;
  detailProduct: DisplayProduct | null = null;
  detailQuantity = 1;
  pageNumber = 1;
  readonly pageSize = 16;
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
  private successTimer: ReturnType<typeof setTimeout> | undefined;
  private errorTimer: ReturnType<typeof setTimeout> | undefined;
  // Signals notify Angular immediately, including when a timer fires.
  private readonly successText = signal('');
  private readonly errorText = signal('');

  get message(): string { return this.successText(); }
  set message(value: string) {
    this.successText.set(value);
    if (this.successTimer !== undefined) clearTimeout(this.successTimer);
    this.successTimer = undefined;
    if (value) {
      this.successTimer = setTimeout(() => {
        this.successText.set('');
        this.successTimer = undefined;
      }, 3500);
    }
  }

  get errorMessage(): string { return this.errorText(); }
  set errorMessage(value: string) {
    this.errorText.set(value);
    if (this.errorTimer !== undefined) clearTimeout(this.errorTimer);
    this.errorTimer = undefined;
    if (value) {
      this.errorTimer = setTimeout(() => {
        this.errorText.set('');
        this.errorTimer = undefined;
      }, 6500);
    }
  }

  ngOnDestroy(): void {
    this.assistantRequest?.unsubscribe();
    if (this.successTimer) clearTimeout(this.successTimer);
    if (this.errorTimer) clearTimeout(this.errorTimer);
  }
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
    this.restoreCart();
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
        this.syncCartWithStock();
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
  get pageCount(): number { return Math.max(1, Math.ceil(this.filteredProducts.length / this.pageSize)); }
  get currentPage(): number { return Math.min(this.pageNumber, this.pageCount); }
  get visibleProducts(): DisplayProduct[] {
    const start = (this.currentPage - 1) * this.pageSize;
    return this.filteredProducts.slice(start, start + this.pageSize);
  }
  changePage(delta: number): void {
    this.pageNumber = Math.max(1, Math.min(this.pageCount, this.currentPage + delta));
  }
  openDetails(product: DisplayProduct): void { this.detailProduct = product; this.detailQuantity = 1; }
  closeDetails(): void { this.detailProduct = null; }
  showSimilarFromDetails(): void {
    const product = this.detailProduct;
    if (!product) return;
    this.closeDetails();
    this.openSimilar(product);
  }
  addDetailToCart(): void {
    if (!this.detailProduct) return;
    const current = this.cart.find(line => line.product.id === this.detailProduct?.id)?.quantity || 0;
    const amount = Math.min(Math.floor(Number(this.detailQuantity) || 0), this.detailProduct.stockQuantity - current);
    for (let i = 0; i < amount; i++) this.addToCart(this.detailProduct);
    this.closeDetails();
  }
  private persistCart(): void {
    try { localStorage.setItem('shopsphere-cart-v1', JSON.stringify(this.cart.map(line => ({id: line.product.id, quantity: line.quantity})))); } catch {}
  }
  private restoreCart(): void {
    try {
      const rows = JSON.parse(localStorage.getItem('shopsphere-cart-v1') || '[]') as {id: number; quantity: number}[];
      if (Array.isArray(rows)) this.cart = rows.filter(row => Number.isFinite(row.id) && Number.isFinite(row.quantity) && row.quantity > 0).map(row => ({product: {id: row.id} as DisplayProduct, quantity: Math.floor(row.quantity)}));
    } catch { this.cart = []; }
  }
  private syncCartWithStock(): void {
    this.cart = this.cart.map(line => {
      const current = this.products.find(p => p.id === line.product.id);
      return current ? {product: current, quantity: Math.min(line.quantity, current.stockQuantity)} : null;
    }).filter((line): line is CartLine => line !== null && line.quantity > 0);
    this.persistCart();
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
    this.persistCart();
    this.message = `${p.name} added to your cart`;
    this.errorMessage = '';
  }
  changeQuantity(id: number, delta: number): void {
    const line = this.cart.find(l => l.product.id === id);
    if (!line) return;
    line.quantity = Math.max(0, Math.min(line.product.stockQuantity, line.quantity + delta));
    this.cart = this.cart.filter(l => l.quantity > 0);
    this.persistCart();
  }
  removeFromCart(id: number): void { this.cart = this.cart.filter(l => l.product.id !== id); this.persistCart(); }
  private matchSuggestedProduct(row: SuggestedProduct): DisplayProduct | undefined {
    const productId = Number(row.productId);
    const byId = this.products.find(product => Number(product.id) === productId);
    if (byId) return byId;

    const requestedName = (row.productName || '').trim().toLowerCase();
    if (!requestedName) return undefined;
    return this.products.find(product => product.name.trim().toLowerCase() === requestedName);
  }

  openSimilar(p: DisplayProduct): void {
    this.selectedProduct = p;
    this.similar = [];
    this.similarLoading = true;
    this.similarMessage = '';

    this.http.get<SuggestedProduct[]>(`/api/vector/products/${p.id}/similar?limit=6`).subscribe({
      next: rows => {
        const suggestions = Array.isArray(rows) ? rows : [];
        const matched = suggestions
          .map(row => this.matchSuggestedProduct(row))
          .filter((item): item is DisplayProduct => item !== undefined && Number(item.id) !== Number(p.id));

        this.similar = Array.from(new Map(matched.map(item => [item.id, item])).values()).slice(0, 6);
        this.similarLoading = false;

        console.log('Similar API results:', suggestions.length, 'Matched catalog products:', this.similar.length);

        if (suggestions.length === 0) {
          this.similarMessage = 'No related products were returned for this item.';
        } else if (this.similar.length === 0) {
          this.similarMessage = 'Related products were found, but they are not available in the current store catalog.';
        } else if (this.similar.length < suggestions.length) {
          this.similarMessage = `Showing ${this.similar.length} available related products.`;
        }
      },
      error: err => {
        console.error('Similar products request failed:', err);
        this.similarLoading = false;
        this.similarMessage = 'Related products are temporarily unavailable.';
      }
    });
  }
  closeSimilar(): void { this.selectedProduct = null; }
  loadPersonalized(): void {
    this.personalized = [];
    if (this.selectedUserId === null) {
      this.recommendationMessage = 'Select a customer to see suggestions.';
      return;
    }
    this.recommendationLoading = true;
    this.recommendationMessage = '';

    this.http.get<SuggestedProduct[]>(`/api/recommendations/users/${this.selectedUserId}?limit=8`).subscribe({
      next: rows => {
        const suggestions = Array.isArray(rows) ? rows : [];
        const matched = suggestions
          .map(row => this.matchSuggestedProduct(row))
          .filter((item): item is DisplayProduct => item !== undefined);
        this.personalized = Array.from(new Map(matched.map(item => [item.id, item])).values());
        this.recommendationLoading = false;
        if (!this.personalized.length) {
          this.recommendationMessage = suggestions.length
            ? 'Suggested products were found, but they are not available in the current store catalog.'
            : 'No suggestions yet. Place an order for this customer, then try again.';
        }
      },
      error: err => {
        console.error('Personalized recommendations request failed:', err);
        this.recommendationLoading = false;
        this.recommendationMessage = 'Suggestions are not available for this customer yet.';
      }
    });
  }
  checkout(): void {
    if (this.selectedUserId === null) { this.errorMessage = 'Please select a customer before checkout.'; return; }
    if (!this.cart.length || this.working) return;
    if (this.cart.some(line => line.quantity > line.product.stockQuantity)) { this.errorMessage = 'Some products are no longer available in the requested quantity.'; return; }
    this.working = true; this.errorMessage = ''; this.message = '';
    const payload = { userId: this.selectedUserId, items: this.cart.map(l => ({ productId: l.product.id, quantity: l.quantity })) };
    this.http.post<OrderSummary>('/api/orders', payload).subscribe({
      next: order => {
        this.lastOrder = order; this.cart = []; this.persistCart(); this.working = false;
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
