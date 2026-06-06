document.addEventListener('DOMContentLoaded', function() {
    
    // ==========================================
    // 1. CONFIGURATION DU THÈME SOMBRE/CLAIR
    // ==========================================
    const themeToggleBtn = document.getElementById('theme-toggle');
    const themeIcon = document.getElementById('theme-toggle-icon');
    
    if (themeToggleBtn && themeIcon) {
        // Restaurer le thème précédent s'il existe
        const currentTheme = localStorage.getItem('theme');
        if (currentTheme === 'dark') {
            document.body.classList.add('dark-mode');
            themeIcon.className = 'fas fa-sun';
        } else {
            document.body.classList.remove('dark-mode');
            themeIcon.className = 'fas fa-moon';
        }
        
        // Basculer le thème au clic
        themeToggleBtn.addEventListener('click', function() {
            document.body.classList.toggle('dark-mode');
            
            let theme = 'light';
            if (document.body.classList.contains('dark-mode')) {
                theme = 'dark';
                themeIcon.className = 'fas fa-sun';
            } else {
                themeIcon.className = 'fas fa-moon';
            }
            
            localStorage.setItem('theme', theme);
        });
    }

    // ==========================================
    // 2. TOAST SYSTEM (NOTIFICATIONS DYNAMIQUES)
    // ==========================================
    const toastEl = document.getElementById('appToast');
    const toastMessage = document.getElementById('toastMessage');
    let bootstrapToast = null;
    
    if (toastEl) {
        bootstrapToast = new bootstrap.Toast(toastEl, { delay: 4000 });
    }
    
    function showNotification(message, isSuccess = true) {
        if (!bootstrapToast || !toastMessage) {
            alert(message);
            return;
        }
        
        toastMessage.textContent = message;
        
        const icon = toastEl.querySelector('.id-toast-icon');
        if (icon) {
            if (isSuccess) {
                icon.className = 'fas fa-check-circle id-toast-icon me-2 text-success';
                toastEl.className = 'toast align-items-center text-white border-0 bg-dark-glass shadow-lg';
            } else {
                icon.className = 'fas fa-exclamation-circle id-toast-icon me-2 text-danger';
                toastEl.className = 'toast align-items-center text-white border-0 bg-dark-glass shadow-lg';
            }
        }
        
        bootstrapToast.show();
    }

    // ==========================================
    // 3. CHARGEMENT ET SYNC DU PANIER OFFCANVAS (AJAX)
    // ==========================================
    const cartOffcanvasEl = document.getElementById('cartOffcanvas');
    let bootstrapCartOffcanvas = null;
    
    if (cartOffcanvasEl) {
        bootstrapCartOffcanvas = new bootstrap.Offcanvas(cartOffcanvasEl);
    }
    
    function loadOffcanvasContent() {
        const bodyContainer = document.getElementById('cart-offcanvas-body');
        if (!bodyContainer) return;
        
        fetch('/cart-offcanvas/')
            .then(response => {
                if (!response.ok) throw new Error("Erreur de chargement");
                return response.text();
            })
            .then(html => {
                bodyContainer.innerHTML = html;
                initOffcanvasEvents(); // Ré-attacher les événements sur le nouveau HTML
            })
            .catch(err => {
                bodyContainer.innerHTML = `<div class="text-center text-danger py-4"><i class="fas fa-exclamation-triangle fa-2x mb-2"></i><p class="small">Erreur de chargement du panier</p></div>`;
                console.error(err);
            });
    }

    // Charger le panier latéral quand l'offcanvas est ouvert manuellement
    if (cartOffcanvasEl) {
        cartOffcanvasEl.addEventListener('show.bs.offcanvas', loadOffcanvasContent);
    }

    // Mettre à jour les badges du nombre d'articles dans la barre de navigation
    function updateNavbarCartBadge(count) {
        const badges = document.querySelectorAll('.badge-cart-count');
        badges.forEach(badge => {
            if (count > 0) {
                badge.textContent = count;
                badge.classList.remove('d-none');
            } else {
                badge.classList.add('d-none');
            }
        });
    }

    // ==========================================
    // 4. BOUTONS AJOUT AU PANIER AJAX (QUICK ADD)
    // ==========================================
    document.addEventListener('click', function(e) {
        const quickAddBtn = e.target.closest('.quick-add-btn');
        if (quickAddBtn) {
            e.preventDefault();
            
            const url = quickAddBtn.dataset.url;
            const productId = quickAddBtn.dataset.productId;
            
            // Si le bouton est cliqué sur la page de détail, on lit la quantité voulue
            let quantity = 1;
            const detailQtyInput = document.getElementById('quantity');
            if (detailQtyInput && e.target.closest('#add-to-cart-btn')) {
                quantity = parseInt(detailQtyInput.value) || 1;
            }
            
            // Animation sur le bouton cliqué
            const originalText = quickAddBtn.innerHTML;
            quickAddBtn.disabled = true;
            quickAddBtn.innerHTML = `<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span>`;
            
            // Requête AJAX
            fetch(`${url}?ajax=1&quantity=${quantity}`)
                .then(response => {
                    if (response.status === 401 || response.url.includes('/login/')) {
                        // Redirection vers connexion si non connecté
                        window.location.href = `/login/?next=${window.location.pathname}`;
                        return;
                    }
                    return response.json();
                })
                .then(data => {
                    quickAddBtn.disabled = false;
                    quickAddBtn.innerHTML = originalText;
                    
                    if (data && data.success) {
                        // Afficher notification
                        showNotification(data.message, true);
                        
                        // Mettre à jour badge navbar
                        updateNavbarCartBadge(data.cart_item_count);
                        
                        // Charger et ouvrir le panier offcanvas
                        loadOffcanvasContent();
                        if (bootstrapCartOffcanvas) {
                            bootstrapCartOffcanvas.show();
                        }
                    }
                })
                .catch(err => {
                    quickAddBtn.disabled = false;
                    quickAddBtn.innerHTML = originalText;
                    showNotification("Impossible d'ajouter cet article.", false);
                    console.error(err);
                });
        }
    });

    // ==========================================
    // 5. GESTION DES QUANTITÉS ET SUPPRESSIONS (OFFCANVAS)
    // ==========================================
    function initOffcanvasEvents() {
        const container = document.getElementById('cart-offcanvas-body');
        if (!container) return;
        
        // Boutons Quantité Moins (-)
        container.querySelectorAll('.btn-qty-dec').forEach(btn => {
            btn.addEventListener('click', function() {
                const itemId = this.dataset.itemId;
                const input = container.querySelector(`.qty-input[data-item-id="${itemId}"]`);
                if (input) {
                    let val = parseInt(input.value) || 1;
                    if (val > 1) {
                        updateItemQuantityAJAX(input, val - 1);
                    }
                }
            });
        });
        
        // Boutons Quantité Plus (+)
        container.querySelectorAll('.btn-qty-inc').forEach(btn => {
            btn.addEventListener('click', function() {
                const itemId = this.dataset.itemId;
                const input = container.querySelector(`.qty-input[data-item-id="${itemId}"]`);
                if (input) {
                    let val = parseInt(input.value) || 1;
                    const max = parseInt(input.max) || 999;
                    if (val < max) {
                        updateItemQuantityAJAX(input, val + 1);
                    } else {
                        showNotification("Quantité maximale en stock atteinte.", false);
                    }
                }
            });
        });
        
        // Bouton Suppression article
        container.querySelectorAll('.remove-offcanvas-item').forEach(btn => {
            btn.addEventListener('click', function(e) {
                e.preventDefault();
                const url = this.dataset.url;
                const row = this.closest('.cart-item-row');
                
                row.style.opacity = '0.5';
                
                fetch(`${url}?ajax=1`)
                    .then(res => res.json())
                    .then(data => {
                        if (data && data.success) {
                            row.style.transition = 'all 0.3s ease';
                            row.style.height = '0px';
                            row.style.padding = '0px';
                            row.style.margin = '0px';
                            row.style.overflow = 'hidden';
                            
                            setTimeout(() => {
                                row.remove();
                                showNotification(data.message, true);
                                updateNavbarCartBadge(data.cart_item_count);
                                loadOffcanvasContent(); // Re-charger pour recalculer ou afficher vide
                                
                                // Si on est sur la page panier principale, la synchroniser aussi
                                syncMainCartPage();
                            }, 300);
                        }
                    })
                    .catch(err => {
                        row.style.opacity = '1';
                        showNotification("Erreur de suppression de l'article.", false);
                        console.error(err);
                    });
            });
        });
    }
    
    // Requête AJAX pour mettre à jour la quantité dans le panier offcanvas
    function updateItemQuantityAJAX(inputEl, newQty) {
        const url = inputEl.dataset.url;
        const itemId = inputEl.dataset.itemId;
        
        const csrfToken = getCookie('csrftoken');
        
        fetch(`${url}?ajax=1`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken,
                'X-Requested-With': 'XMLHttpRequest'
            },
            body: JSON.stringify({ quantity: newQty })
        })
        .then(res => res.json())
        .then(data => {
            if (data && data.success) {
                inputEl.value = newQty;
                
                // Mettre à jour le prix total dans l'offcanvas
                const totalEl = document.querySelector('.cart-offcanvas-total');
                if (totalEl) {
                    totalEl.textContent = data.cart_total.toFixed(2) + ' €';
                }
                
                // Mettre à jour badge navbar
                updateNavbarCartBadge(data.cart_item_count);
                
                // Si la page panier principale est ouverte, la synchroniser
                syncMainCartPage();
            }
        })
        .catch(err => {
            showNotification("Erreur de modification de quantité.", false);
            console.error(err);
        });
    }

    // ==========================================
    // 6. GESTION DU PANIER SUR LA PAGE COMPLETE (CART.HTML)
    // ==========================================
    const cartTable = document.getElementById('cart-table');
    
    if (cartTable) {
        initCartPageEvents();
    }
    
    function initCartPageEvents() {
        // Boutons quantité moins (-)
        document.querySelectorAll('.btn-qty-page-dec').forEach(btn => {
            btn.addEventListener('click', function() {
                const itemId = this.dataset.itemId;
                const input = document.querySelector(`.qty-page-input[data-item-id="${itemId}"]`);
                if (input) {
                    let val = parseInt(input.value) || 1;
                    if (val > 1) {
                        updateItemQuantityPageAJAX(input, val - 1);
                    }
                }
            });
        });
        
        // Boutons quantité plus (+)
        document.querySelectorAll('.btn-qty-page-inc').forEach(btn => {
            btn.addEventListener('click', function() {
                const itemId = this.dataset.itemId;
                const input = document.querySelector(`.qty-page-input[data-item-id="${itemId}"]`);
                if (input) {
                    let val = parseInt(input.value) || 1;
                    const max = parseInt(input.max) || 999;
                    if (val < max) {
                        updateItemQuantityPageAJAX(input, val + 1);
                    } else {
                        showNotification("Quantité maximale en stock atteinte.", false);
                    }
                }
            });
        });
        
        // Bouton supprimer article page panier
        document.querySelectorAll('.remove-page-item').forEach(btn => {
            btn.addEventListener('click', function(e) {
                e.preventDefault();
                
                if (!confirm("⚠️ Retirer cet article du panier ?")) return;
                
                const url = this.dataset.url;
                const itemId = this.dataset.itemId;
                const row = document.getElementById(`cart-row-${itemId}`);
                
                if (row) {
                    row.style.opacity = '0.5';
                }
                
                fetch(`${url}?ajax=1`)
                    .then(res => res.json())
                    .then(data => {
                        if (data && data.success) {
                            if (row) {
                                row.style.transition = 'all 0.3s ease';
                                row.style.transform = 'translateX(-30px)';
                                row.style.opacity = '0';
                                setTimeout(() => {
                                    row.remove();
                                    updatePageTotals(data);
                                    
                                    // Si le panier est vide après suppression
                                    if (data.cart_item_count === 0) {
                                        location.reload(); // Recharger pour avoir le layout panier vide
                                    }
                                }, 300);
                            }
                            updateNavbarCartBadge(data.cart_item_count);
                            showNotification(data.message, true);
                        }
                    })
                    .catch(err => {
                        if (row) row.style.opacity = '1';
                        showNotification("Erreur de suppression de l'article.", false);
                        console.error(err);
                    });
            });
        });
    }
    
    // Modifier quantité AJAX sur la page panier
    function updateItemQuantityPageAJAX(inputEl, newQty) {
        const url = inputEl.dataset.url;
        const itemId = inputEl.dataset.itemId;
        const csrfToken = getCookie('csrftoken');
        
        fetch(`${url}?ajax=1`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken,
                'X-Requested-With': 'XMLHttpRequest'
            },
            body: JSON.stringify({ quantity: newQty })
        })
        .then(res => res.json())
        .then(data => {
            if (data && data.success) {
                inputEl.value = newQty;
                
                // Mettre à jour le prix de la ligne
                const itemTotalEl = document.getElementById(`item-total-${itemId}`);
                if (itemTotalEl) {
                    itemTotalEl.textContent = data.item_total.toFixed(2) + ' €';
                }
                
                // Mettre à jour totaux de page et badge
                updatePageTotals(data);
                updateNavbarCartBadge(data.cart_item_count);
            }
        })
        .catch(err => {
            showNotification("Erreur de modification de quantité.", false);
            console.error(err);
        });
    }
    
    // Mettre à jour les totaux textuels de la page panier complet
    function updatePageTotals(data) {
        const subtotalEl = document.querySelector('.cart-page-subtotal');
        const totalEl = document.querySelector('.cart-page-total');
        
        if (subtotalEl) subtotalEl.textContent = data.cart_total.toFixed(2) + ' €';
        if (totalEl) totalEl.textContent = data.cart_total.toFixed(2) + ' €';
    }
    
    // Fonction utilitaire pour rafraîchir la page panier principal si modifications faites depuis le volet latéral
    function syncMainCartPage() {
        if (document.getElementById('cart-table')) {
            // Un rechargement simple ou une requête fetch permet de tout synchroniser facilement
            // Pour éviter un rafraîchissement brusque, on recharge uniquement si c'est nécessaire.
            setTimeout(() => {
                location.reload();
            }, 500);
        }
    }

    // ==========================================
    // 7. QUANTITÉ SUR LA FICHE DÉTAIL PRODUIT
    // ==========================================
    const qtyDetailDec = document.querySelector('.btn-qty-detail-dec');
    const qtyDetailInc = document.querySelector('.btn-qty-detail-inc');
    const qtyDetailInput = document.getElementById('quantity');
    
    if (qtyDetailInput) {
        const maxStock = parseInt(qtyDetailInput.max) || 999;
        
        if (qtyDetailDec) {
            qtyDetailDec.addEventListener('click', function() {
                let val = parseInt(qtyDetailInput.value) || 1;
                if (val > 1) {
                    qtyDetailInput.value = val - 1;
                }
            });
        }
        
        if (qtyDetailInc) {
            qtyDetailInc.addEventListener('click', function() {
                let val = parseInt(qtyDetailInput.value) || 1;
                if (val < maxStock) {
                    qtyDetailInput.value = val + 1;
                } else {
                    showNotification("Quantité maximale disponible atteinte.", false);
                }
            });
        }
    }

    // ==========================================
    // 8. FILTRES DYNAMIQUES ET RECHERCHE LIVE (BOUTIQUE)
    // ==========================================
    const searchInput = document.getElementById('product-search');
    const genderRadios = document.querySelectorAll('.filter-gender-input');
    const productsCountBadge = document.getElementById('products-count-badge');
    
    // Recherche live : filtre les cartes visibles par nom/marque sans recharger
    if (searchInput) {
        searchInput.addEventListener('input', function() {
            const query = this.value.toLowerCase().trim();
            let visibleCount = 0;
            
            document.querySelectorAll('.product-item').forEach(item => {
                const name = item.dataset.name || '';
                const brand = item.dataset.brand || '';
                const matches = query === '' || name.includes(query) || brand.includes(query);
                
                item.style.display = matches ? '' : 'none';
                if (matches) visibleCount++;
            });
            
            if (productsCountBadge) {
                productsCountBadge.textContent = `${visibleCount} article(s)`;
            }
        });
    }

    // ==========================================
    // FONCTIONS UTILITAIRES (COOKIES & CSRF)
    // ==========================================
    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }
});