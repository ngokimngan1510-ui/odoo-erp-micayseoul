/** @odoo-module **/

export async function createTransaction(orderName, amount) {

    const response = await fetch("/pos_payment/create_transaction", {
        method: "POST",
        credentials: "same-origin",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify({
            jsonrpc: "2.0",
            method: "call",
            params: {
                order_name: orderName,
                amount: amount,
            },
            id: 1,
        }),
    });

    const result = await response.json();

    if (result.error) {
        throw new Error(result.error.data.message);
    }

    return result.result;
}

export async function checkStatus(transactionId) {

    const response = await fetch("/pos_payment/check_status", {
        method: "POST",
        credentials: "same-origin",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify({
            jsonrpc: "2.0",
            method: "call",
            params: {
                transaction_id: transactionId,
            },
            id: 2,
        }),
    });

    const result = await response.json();

    console.log(result);

    return result.result.status;
}