// Smooth scrolling for navigation links
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    });
});

// Mobile hamburger menu functionality
const hamburger = document.querySelector('.hamburger');
const navMenu = document.querySelector('.nav-menu');

if (hamburger && navMenu) {
    hamburger.addEventListener('click', () => {
        hamburger.classList.toggle('active');
        navMenu.classList.toggle('active');
    });

    // Close mobile menu when clicking on a nav link
    document.querySelectorAll('.nav-link').forEach(link => {
        link.addEventListener('click', () => {
            hamburger.classList.remove('active');
            navMenu.classList.remove('active');
        });
    });
}

// Navigation dropdown functionality
document.addEventListener('DOMContentLoaded', () => {
    const dropdowns = document.querySelectorAll('.nav-dropdown');
    
    dropdowns.forEach(dropdown => {
        const trigger = dropdown.querySelector('.nav-trigger');
        const content = dropdown.querySelector('.nav-dropdown-content');
        
        if (trigger && content) {
            // Toggle dropdown on click
            trigger.addEventListener('click', (e) => {
                e.stopPropagation();
                
                // Close other dropdowns
                dropdowns.forEach(otherDropdown => {
                    if (otherDropdown !== dropdown) {
                        otherDropdown.classList.remove('active');
                        otherDropdown.querySelector('.nav-trigger').setAttribute('aria-expanded', 'false');
                    }
                });
                
                // Toggle current dropdown
                const isActive = dropdown.classList.contains('active');
                dropdown.classList.toggle('active');
                trigger.setAttribute('aria-expanded', !isActive);
            });
            
            // Show dropdown on hover (desktop only)
            if (window.innerWidth > 768) {
                dropdown.addEventListener('mouseenter', () => {
                    dropdown.classList.add('active');
                    trigger.setAttribute('aria-expanded', 'true');
                });
                
                dropdown.addEventListener('mouseleave', () => {
                    dropdown.classList.remove('active');
                    trigger.setAttribute('aria-expanded', 'false');
                });
            }
        }
    });
    
    // Close dropdowns when clicking outside
    document.addEventListener('click', () => {
        dropdowns.forEach(dropdown => {
            dropdown.classList.remove('active');
            dropdown.querySelector('.nav-trigger').setAttribute('aria-expanded', 'false');
        });
    });
    
    // Handle window resize
    window.addEventListener('resize', () => {
        if (window.innerWidth <= 768) {
            // Remove hover listeners on mobile
            dropdowns.forEach(dropdown => {
                dropdown.classList.remove('active');
            });
        }
    });
});

// Add scroll effect to navbar
window.addEventListener('scroll', () => {
    const navbar = document.querySelector('.navbar');
    if (window.scrollY > 100) {
        navbar.style.background = 'rgba(3, 3, 3, 0.98)';
        navbar.style.boxShadow = '0 2px 20px rgba(0, 0, 0, 0.3)';
    } else {
        navbar.style.background = 'rgba(3, 3, 3, 0.95)';
        navbar.style.boxShadow = 'none';
    }
});

// Add intersection observer for fade-in animations
const observerOptions = {
    threshold: 0.1,
    rootMargin: '0px 0px -50px 0px'
};

const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
        if (entry.isIntersecting) {
            entry.target.style.opacity = '1';
            entry.target.style.transform = 'translateY(0)';
        }
    });
}, observerOptions);

// Observe elements for animation
document.addEventListener('DOMContentLoaded', () => {
    const animateElements = document.querySelectorAll('.feature-card, .step, .cta-content');
    
    animateElements.forEach(el => {
        el.style.opacity = '0';
        el.style.transform = 'translateY(30px)';
        el.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
        observer.observe(el);
    });
});

// Add hover effects to demo text
document.addEventListener('DOMContentLoaded', () => {
    const demoSpans = document.querySelectorAll('.demo-text span');
    
    demoSpans.forEach(span => {
        span.addEventListener('mouseenter', function() {
            this.style.transform = 'scale(1.05)';
            this.style.transition = 'transform 0.2s ease';
            
            // Show tooltip with level info
            const tooltip = document.createElement('div');
            tooltip.className = 'tooltip';
            tooltip.textContent = `CEFR Level: ${this.className.split('-')[1].toUpperCase()}`;
            tooltip.style.cssText = `
                position: absolute;
                background: #333;
                color: white;
                padding: 8px 12px;
                border-radius: 4px;
                font-size: 12px;
                white-space: nowrap;
                z-index: 1000;
                pointer-events: none;
                opacity: 0;
                transition: opacity 0.2s ease;
            `;
            
            document.body.appendChild(tooltip);
            
            const rect = this.getBoundingClientRect();
            tooltip.style.left = rect.left + (rect.width / 2) - (tooltip.offsetWidth / 2) + 'px';
            tooltip.style.top = rect.top - tooltip.offsetHeight - 8 + 'px';
            
            setTimeout(() => tooltip.style.opacity = '1', 10);
            
            this.tooltip = tooltip;
        });
        
        span.addEventListener('mouseleave', function() {
            this.style.transform = 'scale(1)';
            
            if (this.tooltip) {
                this.tooltip.style.opacity = '0';
                setTimeout(() => {
                    if (this.tooltip && this.tooltip.parentNode) {
                        this.tooltip.parentNode.removeChild(this.tooltip);
                    }
                }, 200);
            }
        });
    });
});

// Add click handlers for CTA buttons
document.addEventListener('DOMContentLoaded', () => {
    const ctaButtons = document.querySelectorAll('.btn');
    
    ctaButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            // Add ripple effect
            const ripple = document.createElement('span');
            const rect = this.getBoundingClientRect();
            const size = Math.max(rect.width, rect.height);
            const x = e.clientX - rect.left - size / 2;
            const y = e.clientY - rect.top - size / 2;
            
            ripple.style.cssText = `
                position: absolute;
                border-radius: 50%;
                background: rgba(255, 255, 255, 0.3);
                transform: scale(0);
                animation: ripple 0.6s linear;
                width: ${size}px;
                height: ${size}px;
                left: ${x}px;
                top: ${y}px;
                pointer-events: none;
            `;
            
            this.style.position = 'relative';
            this.style.overflow = 'hidden';
            this.appendChild(ripple);
            
            setTimeout(() => {
                ripple.remove();
            }, 600);
        });
    });
});

// Add CSS for ripple animation
const style = document.createElement('style');
style.textContent = `
    @keyframes ripple {
        to {
            transform: scale(4);
            opacity: 0;
        }
    }
    
    .nav-menu.active {
        display: flex !important;
        position: absolute;
        top: 100%;
        left: 0;
        right: 0;
        background: white;
        flex-direction: column;
        padding: 1rem;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        gap: 1rem;
    }
    
    .hamburger.active span:nth-child(1) {
        transform: rotate(-45deg) translate(-5px, 6px);
    }
    
    .hamburger.active span:nth-child(2) {
        opacity: 0;
    }
    
    .hamburger.active span:nth-child(3) {
        transform: rotate(45deg) translate(-5px, -6px);
    }
    
    @media (max-width: 768px) {
        .nav-menu {
            display: none;
        }
    }
`;

document.head.appendChild(style);

// Pricing toggle functionality
document.addEventListener('DOMContentLoaded', () => {
    const billingToggle = document.getElementById('billing-toggle');
    const priceAmount = document.querySelector('.price-amount');
    const pricePeriod = document.querySelector('.price-period');
    const billingText = document.querySelector('.billing-text');
    
    if (billingToggle && priceAmount && pricePeriod && billingText) {
        // Add transition effects
        priceAmount.style.transition = 'all 0.3s ease';
        pricePeriod.style.transition = 'all 0.3s ease';
        billingText.style.transition = 'all 0.3s ease';
        
        billingToggle.addEventListener('change', function() {
            console.log('Toggle changed:', this.checked); // Debug log
            
            if (this.checked) {
                // Yearly pricing
                console.log('Switching to yearly'); // Debug log
                priceAmount.textContent = priceAmount.getAttribute('data-yearly');
                pricePeriod.textContent = pricePeriod.getAttribute('data-yearly');
                billingText.textContent = billingText.getAttribute('data-yearly');
            } else {
                // Monthly pricing
                console.log('Switching to monthly'); // Debug log
                priceAmount.textContent = priceAmount.getAttribute('data-monthly');
                pricePeriod.textContent = pricePeriod.getAttribute('data-monthly');
                billingText.textContent = billingText.getAttribute('data-monthly');
            }
        });
        
        // Test the toggle functionality
        console.log('Pricing toggle initialized');
        console.log('Data attributes:', {
            monthly: priceAmount.getAttribute('data-monthly'),
            yearly: priceAmount.getAttribute('data-yearly')
        });
    } else {
        console.log('Pricing elements not found:', {
            toggle: !!billingToggle,
            amount: !!priceAmount,
            period: !!pricePeriod,
            billing: !!billingText
        });
    }
}); 