// Mejoras visuales únicamente: no altera valores, validaciones ni envío del formulario.
(() => {
    const root = document.querySelector('.entrada-doc');
    if (!root) return;
    [['Tema', 'contadorTema'], ['ObservacionRecepcion', 'contadorObservacion']].forEach(([fieldId, counterId]) => {
        const field = document.getElementById(fieldId);
        const counter = document.getElementById(counterId);
        if (!field || !counter) return;
        const update = () => { counter.textContent = `${field.value.length} / ${field.maxLength} caracteres`; };
        field.addEventListener('input', update);
        update();
    });
    const container = document.getElementById('documentosRequeridos');
    const summary = document.getElementById('resumenAdjuntos');
    if (!container || !summary) return;
    const updateFiles = () => {
        const inputs = [...container.querySelectorAll('input[type="file"]')];
        let available = 0;
        inputs.forEach(input => {
            const card = input.closest('.entrada-document');
            if (!card) return;
            const file = input.files && input.files[0];
            const hasCurrent = card.dataset.archivoActual === 'true';
            card.classList.toggle('has-file', Boolean(file) || hasCurrent);
            if (file || hasCurrent) available++;
            let feedback = card.querySelector('.entrada-file-feedback');
            if (file) {
                if (!feedback) {
                    feedback = document.createElement('span');
                    feedback.className = 'entrada-file-feedback';
                    input.insertAdjacentElement('afterend', feedback);
                }
                feedback.textContent = `Seleccionado: ${file.name} · ${(file.size / 1024 / 1024).toFixed(2)} MB`;
            } else if (feedback) {
                feedback.remove();
            }
        });
        summary.textContent = inputs.length ? `${available} de ${inputs.length} documentos con archivo` : 'Sin documentos para adjuntar';
    };
    container.addEventListener('change', updateFiles);
    // Se observan solo las filas reemplazadas por el cargador ya existente.
    new MutationObserver(updateFiles).observe(container, { childList: true });
    updateFiles();
})();
