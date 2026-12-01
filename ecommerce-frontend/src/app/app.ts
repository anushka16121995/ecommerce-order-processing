import { Component, OnInit, inject } from '@angular/core';
import { CommonModule } from '@angular/common';

import { ProductService } from './services/product';
import { Product } from './models/product';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './app.html',
  styleUrl: './app.scss'
})
export class App implements OnInit {

  private productService = inject(ProductService);

  products: Product[] = [];

  loading = true;

  errorMessage = '';

  ngOnInit(): void {
    this.loadProducts();
  }

  getProductImage(product: Product): string {

    const name = product.name.toLowerCase();

    if (
      name.includes('headphone') ||
      name.includes('earbud') ||
      name.includes('speaker')
    ) {
      return '/product-images/01-audio.svg';
    }

    if (
      name.includes('laptop') ||
      name.includes('tablet')
    ) {
      return '/product-images/02-laptops-tablets.svg';
    }

    return '/product-images/01-audio.svg';
  }

  loadProducts(): void {

    this.productService.getProducts().subscribe({

      next: (data) => {
        this.products = data;
        this.loading = false;
      },

      error: (error) => {
        console.error(error);
        this.errorMessage = 'Unable to load products.';
        this.loading = false;
      }

    });
  }
}
