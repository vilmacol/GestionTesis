const validarPassword = () => {
    const actual = document.getElementById("passActual").value;
    const pass = document.getElementById("pass").value;
    const confirmation = document.getElementById("confirmarPass").value;
    const igualAActual = actual.length > 0 && pass === actual;
    const valid = /^(?=.*[A-Z])(?=.*[\W_]).{8,}$/.test(pass) && !igualAActual;
    const matches = pass === confirmation && confirmation.length > 0;
    document.getElementById("error-pass").textContent = pass.length < 8
        ? "La contraseña debe tener al menos 8 caracteres."
        : igualAActual ? "La nueva contraseña no debe ser igual a la actual."
        : !valid ? "La contraseña debe incluir al menos una mayúscula y un carácter especial." : "";
    document.getElementById("error-confirmar").textContent = pass !== confirmation ? "Las contraseñas no coinciden." : "";
    const ok = actual.length > 0 && valid && matches;
    document.getElementById("btnGuardar").disabled = !ok;
    return ok;
};

const actualizarPassword = async (event) => {
    event.preventDefault();
    if (!validarPassword()) return;
    const loader = document.getElementById("loader_login");
    const message = document.getElementById("mensajePassword");
    loader.style.visibility = "visible";
    document.getElementById("btnGuardar").disabled = true;
    message.textContent = "";
    try {
        const response = await axios.post("/Login/ActualizarPassword",
            new FormData(document.getElementById("FormLogin")), {
                headers: { 'X-Response-View': 'Json' }
            });
        if (response.data.success) {
            window.location.href = response.data.redirect;
        } else {
            message.textContent = response.data.message || "No se pudo actualizar la contraseña.";
        }
    } catch {
        message.textContent = "No se pudo actualizar la contraseña. Verificá tu sesión e intentá nuevamente.";
    } finally {
        loader.style.visibility = "hidden";
        validarPassword();
    }
};

validarPassword();



