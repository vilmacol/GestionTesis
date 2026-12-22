function ensureSystemErrorModal() {
    let modal = document.getElementById('systemErrorModal');

    if (modal) {
        return modal;
    }

    modal = document.createElement('div');
    modal.className = 'modal fade';
    modal.id = 'systemErrorModal';
    modal.tabIndex = -1;
    modal.setAttribute('aria-hidden', 'true');
    modal.innerHTML = `
        <div class="modal-dialog modal-dialog-centered">
            <div class="modal-content">
                <div class="modal-header bg-danger text-white">
                    <h5 class="modal-title">No se pudo completar la accion</h5>
                    <button class="btn-close btn-close-white" type="button" data-bs-dismiss="modal" aria-label="Close"></button>
                </div>
                <div class="modal-body">
                    <div class="d-flex gap-3">
                        <div class="text-danger fs-4">
                            <i class="fa fa-circle-exclamation"></i>
                        </div>
                        <div>
                            <p class="mb-2 fw-semibold">Revise el siguiente mensaje:</p>
                            <ul class="mb-0 ps-3" id="systemErrorModalMessages"></ul>
                        </div>
                    </div>
                </div>
                <div class="modal-footer">
                    <button class="btn btn-danger" type="button" data-bs-dismiss="modal">Entendido</button>
                </div>
            </div>
        </div>`;

    document.body.appendChild(modal);
    return modal;
}

function showSystemErrorModal(messages) {
    const modal = ensureSystemErrorModal();
    const list = modal.querySelector('#systemErrorModalMessages');
    const safeMessages = (Array.isArray(messages) && messages.length > 0)
        ? messages
        : ['Ocurrio un error inesperado. Intente nuevamente.'];

    list.innerHTML = '';

    safeMessages.forEach(message => {
        const item = document.createElement('li');
        item.textContent = message;
        list.appendChild(item);
    });

    bootstrap.Modal.getOrCreateInstance(modal).show();
}

function extractValidationMessages(html) {
    const parser = new DOMParser();
    const doc = parser.parseFromString(html, 'text/html');
    const messages = [];

    doc.querySelectorAll('.validation-summary-errors li, [data-valmsg-summary="true"] li, .text-danger li').forEach(item => {
        const message = item.textContent.trim();
        if (message) {
            messages.push(message);
        }
    });

    if (messages.length === 0) {
        doc.querySelectorAll('.field-validation-error, .text-danger').forEach(item => {
            const message = item.textContent.trim();
            if (message) {
                messages.push(message);
            }
        });
    }

    return [...new Set(messages)];
}

async function openAbmModal(url) {
    const modalContent = document.getElementById('abmModalContent');
    const modalElement = document.getElementById('abmModal');

    if (!modalContent || !modalElement) {
        window.location.href = url;
        return;
    }

    modalContent.innerHTML = `
        <div class="modal-body text-center py-5">
            <div class="spinner-border text-primary" role="status"></div>
            <p class="mt-3 mb-0">Cargando...</p>
        </div>`;

    bootstrap.Modal.getOrCreateInstance(modalElement).show();

    try {
        const response = await fetch(url, {
            headers: {
                'X-Requested-With': 'XMLHttpRequest'
            }
        });

        const html = await response.text();

        if (!response.ok) {
            const messages = extractValidationMessages(html);
            showSystemErrorModal(messages.length > 0 ? messages : [`Error ${response.status}: no se pudo abrir la pantalla solicitada.`]);
            return;
        }

        modalContent.innerHTML = html;
    } catch {
        showSystemErrorModal(['No se pudo conectar con el servidor. Verifique la conexion e intente nuevamente.']);
    }
}

document.addEventListener('submit', async event => {
    const form = event.target;
    const abmModal = form.closest('#abmModal');

    if (!abmModal) {
        return;
    }

    event.preventDefault();

    const submitButton = form.querySelector('[type="submit"]');
    const originalButtonHtml = submitButton?.innerHTML;

    if (submitButton) {
        submitButton.disabled = true;
        submitButton.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Guardando';
    }

    try {
        const response = await fetch(form.action, {
            method: form.method || 'POST',
            body: new FormData(form),
            headers: {
                'X-Requested-With': 'XMLHttpRequest'
            }
        });

        if (response.redirected) {
            window.location.href = response.url;
            return;
        }

        const html = await response.text();
        const modalContent = document.getElementById('abmModalContent');
        const messages = extractValidationMessages(html);

        if (!response.ok) {
            showSystemErrorModal(messages.length > 0 ? messages : [`Error ${response.status}: no se pudo procesar la solicitud.`]);
            return;
        }

        if (messages.length > 0) {
            if (modalContent) {
                modalContent.innerHTML = html;
            }

            showSystemErrorModal(messages);
            return;
        }

        window.location.reload();
    } catch {
        showSystemErrorModal(['No se pudo conectar con el servidor. Verifique la conexion e intente nuevamente.']);
    } finally {
        if (submitButton && originalButtonHtml) {
            submitButton.disabled = false;
            submitButton.innerHTML = originalButtonHtml;
        }
    }
});
