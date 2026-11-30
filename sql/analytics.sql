-- ==========================================
-- CONSULTA 1: DISTRIBUCIÓN DE PEDIDOS
-- ==========================================

SELECT
    order_status,
    COUNT(*) AS total_orders,
    ROUND(
        COUNT(*) * 100.0 / (SELECT COUNT(*) FROM orders),
        2
    ) AS percentage
FROM orders
GROUP BY order_status
ORDER BY total_orders DESC;

-- ==========================================
-- CONSULTA 2: ANÁLISIS DE MÉTODOS DE PAGO
-- ==========================================

SELECT
    p.payment_type,
    COUNT(*) AS total_payments,
    COUNT(DISTINCT p.order_id) AS total_orders,
    SUM(p.payment_value) AS total_amount,
    ROUND(AVG(p.payment_value), 2) AS average_payment
FROM order_payments AS p
INNER JOIN orders AS o
    ON p.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY p.payment_type
ORDER BY total_amount DESC;

-- ==========================================
-- CONSULTA 3: EVOLUCIÓN MENSUAL DE VENTAS
-- ==========================================

SELECT
    DATE_TRUNC('month', o.order_purchase_timestamp) AS month,
    COUNT(DISTINCT o.order_id) AS total_orders,
    SUM(p.payment_value) AS total_amount
FROM orders AS o
INNER JOIN order_payments AS p
    ON o.order_id = p.order_id
WHERE o.order_status = 'delivered'
GROUP BY month
ORDER BY month ASC;

-- ==========================================
-- CONSULTA 4: CATEGORÍAS MÁS VENDIDAS
-- ==========================================

SELECT
    p.product_category_name AS category,
    COUNT(*) AS total_items,
    SUM(i.price) AS total_sales,
    ROUND(AVG(i.price), 2) AS average_price
FROM order_items AS i
INNER JOIN products AS p
    ON i.product_id = p.product_id
INNER JOIN orders AS o
    ON i.order_id = o.order_id
WHERE o.order_status = 'delivered'
    AND p.product_category_name IS NOT NULL
GROUP BY p.product_category_name
ORDER BY total_sales DESC
LIMIT 10;

-- ==========================================
-- CONSULTA 5: DISTRIBUCIÓN GEOGRÁFICA
-- ==========================================

SELECT
    c.customer_state AS state,
    COUNT(DISTINCT c.customer_unique_id) AS total_customers,
    COUNT(o.order_id) AS total_orders
FROM customers AS c
INNER JOIN orders AS o
    ON c.customer_id = o.customer_id
WHERE o.order_status = 'delivered'
GROUP BY c.customer_state
ORDER BY total_customers DESC
LIMIT 10;

-- ==========================================
-- CONSULTA 6: CUMPLIMIENTO DE ENTREGAS
-- ==========================================

SELECT
    COUNT(*) AS total_deliveries,

    COUNT(*) FILTER (
        WHERE order_delivered_customer_date::date
            <= order_estimated_delivery_date::date
    ) AS on_time_deliveries,

    COUNT(*) FILTER (
        WHERE order_delivered_customer_date::date
            > order_estimated_delivery_date::date
    ) AS late_deliveries,

    ROUND(
        COUNT(*) FILTER (
            WHERE order_delivered_customer_date::date
                <= order_estimated_delivery_date::date
        ) * 100.0 / NULLIF(COUNT(*), 0),
        2
    ) AS on_time_percentage

FROM orders

WHERE order_status = 'delivered'
    AND order_delivered_customer_date IS NOT NULL;


