
/* =========================================
   ENTREGA SMART - FUNCIONAMIENTO DEL SISTEMA
========================================= */

const API = window.location.origin;

const $ = id => document.getElementById(id);

let temporizadorToast;
let especificacion = null;
let qrUrl = null;

const modulos = {
    clientes: {
        titulo: "Clientes",
        ruta: "/clientes",
        id: "id_cliente"
    },
    categorias: {
        titulo: "Categorias",
        ruta: "/categorias",
        id: "id_categoria"
    },
    productos: {
        titulo: "Productos",
        ruta: "/productos",
        id: "id_producto"
    },
    pedidos: {
        titulo: "Pedidos",
        ruta: "/pedidos",
        id: "id_pedido"
    },
    repartidores: {
        titulo: "Repartidores",
        ruta: "/repartidores",
        id: "id_repartidor"
    },
    entregas: {
        titulo: "Entregas",
        ruta: "/entregas",
        id: "id_entrega"
    },
    alertas: {
        titulo: "Alertas",
        ruta: "/alertas",
        id: "id_alerta"
    },
    incidencias: {
        titulo: "Incidencias",
        ruta: "/incidencias",
        id: "id_incidencia"
    }
};

/* CONEXION CON LA API */

async function solicitar(ruta, opciones = {}) {
    const respuesta = await fetch(API + ruta, {
        ...opciones,
        headers: {
            "Content-Type": "application/json",
            ...opciones.headers
        }
    });

    if (!respuesta.ok) {
        const error = await respuesta.json().catch(() => ({}));

        throw new Error(
            typeof error.detail === "string"
                ? error.detail
                : JSON.stringify(error.detail || "Error de solicitud")
        );
    }

    if (respuesta.status === 204) return null;

    return respuesta.json();
}

/* SEGURIDAD Y FORMATO */

function escapar(valor) {
    return String(valor ?? "").replace(
        /[&<>"']/g,
        caracter => ({
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#39;"
        })[caracter]
    );
}

function etiqueta(texto) {
    return texto.replaceAll("_", " ")
        .replace(/^./, letra => letra.toUpperCase());
}

function moneda(valor) {
    return "B/. " + Number(valor || 0).toFixed(2);
}

function mostrarValor(valor, campo = "") {
    if (valor === null || valor === undefined) return "—";

    if (campo.startsWith("fecha")) {
        const fecha = new Date(valor);

        return isNaN(fecha)
            ? valor
            : fecha.toLocaleString("es-PA");
    }

    if (
        campo.includes("precio") ||
        campo.includes("monto") ||
        campo === "total_pedido"
    ) {
        return moneda(valor);
    }

    if (typeof valor === "object") {
        return JSON.stringify(valor);
    }

    return String(valor);
}

/* NOTIFICACIONES */

function notificar(mensaje, tipo = "success") {
    const toast = $("toast");

    toast.textContent = mensaje;
    toast.className = "toast show " + tipo;

    clearTimeout(temporizadorToast);

    temporizadorToast = setTimeout(() => {
        toast.className = "toast";
    }, 4500);
}

/* SEMAFORO INTELIGENTE */

function estadoBadge(estado) {
    const texto = String(estado || "");
    const valor = texto.toLowerCase();

    let clase = "status-gray";

    if (
        valor.includes("rojo") ||
        valor.includes("retras") ||
        valor.includes("cancel")
    ) {
        clase = "status-red";
    } else if (
        valor.includes("amarillo") ||
        valor.includes("riesgo") ||
        valor.includes("pendiente")
    ) {
        clase = "status-yellow";
    } else if (
        valor.includes("entregado") ||
        valor.includes("reparto")
    ) {
        clase = "status-blue";
    } else if (
        valor.includes("verde") ||
        valor.includes("tiempo") ||
        valor.includes("disponible")
    ) {
        clase = "status-green";
    }

    return `<span class="status-badge ${clase}">
        ${escapar(texto)}
    </span>`;
}

function dibujarSemaforo(datos) {
    $("tabla-semaforo").innerHTML = datos.length
        ? datos.map(fila => `
            <tr>
                <td>#${escapar(fila.id_pedido)}</td>
                <td>${escapar(fila.cliente)}</td>
                <td>${escapar(fila.repartidor)}</td>
                <td>${escapar(
                    mostrarValor(fila.fecha_limite, "fecha_limite")
                )}</td>
                <td>${estadoBadge(fila.estado_entrega)}</td>
                <td>${estadoBadge(fila.semaforo)}</td>
            </tr>
        `).join("")
        : `<tr><td colspan="6">Sin entregas registradas</td></tr>`;
}

/* GRAFICOS */

function dibujarGrafico(contenedor, datos, dinero = false) {
    const entradas = Object.entries(datos);

    const maximo = Math.max(
        1,
        ...entradas.map(([, valor]) => Number(valor) || 0)
    );

    const colores = [
        "#2563eb",
        "#16a34a",
        "#d97706",
        "#dc2626",
        "#64748b"
    ];

    $(contenedor).innerHTML = entradas.length
        ? entradas.map(([nombre, valor], indice) => {
            const ancho = Math.max(
                0,
                Number(valor) / maximo * 100
            );

            return `
                <div class="chart-row">
                    <div class="chart-label">
                        <span>${escapar(nombre)}</span>
                        <strong>
                            ${escapar(dinero ? moneda(valor) : valor)}
                        </strong>
                    </div>

                    <div class="chart-track">
                        <div class="chart-bar"
                            style="width:${ancho}%;
                            background:${colores[indice % colores.length]}">
                        </div>
                    </div>
                </div>
            `;
        }).join("")
        : "<p>Sin datos registrados.</p>";
}

/* PANEL DE CONTROL */

async function cargarInicio() {
    const estado = $("api-status");

    try {
        const [
            pedidos,
            entregas,
            alertas,
            incidencias,
            semaforo
        ] = await Promise.all([
            solicitar("/pedidos"),
            solicitar("/entregas"),
            solicitar("/alertas"),
            solicitar("/incidencias"),
            solicitar("/reportes/semaforo")
        ]);

        $("total-pedidos").textContent = pedidos.length;

        $("total-entregados").textContent = entregas.filter(
            e => e.estado_entrega === "Entregado"
        ).length;

        $("total-alertas").textContent = alertas.filter(
            a => String(a.estado_alerta).toLowerCase()
                === "pendiente"
        ).length;

        const totalPerdidas = incidencias.reduce(
            (total, i) => total + Number(i.monto_perdida || 0),
            0
        );

        $("total-perdidas").textContent = moneda(totalPerdidas);

        dibujarSemaforo(semaforo);

        const estados = Object.create(null);

        pedidos.forEach(pedido => {
            const nombre = pedido.estado_pedido || "Sin estado";

            estados[nombre] = (estados[nombre] || 0) + 1;
        });

        dibujarGrafico("grafico-pedidos", estados);

        const perdidas = Object.create(null);

        incidencias.forEach(incidencia => {
            const tipo = incidencia.tipo_incidencia || "Otro";

            perdidas[tipo] = (perdidas[tipo] || 0)
                + Number(incidencia.monto_perdida || 0);
        });

        dibujarGrafico("grafico-perdidas", perdidas, true);

        estado.textContent = "● Sistema conectado";
        estado.className = "connection-status connected";

    } catch (error) {
        estado.textContent = "Sin conexion";
        estado.className = "connection-status disconnected";

        notificar(error.message, "error");
    }
}

/* TABLAS GENERALES */

function construirTabla(datos, acciones = null) {
    if (!datos.length) {
        return "<p>No hay registros disponibles.</p>";
    }

    const columnas = Object.keys(datos[0]);

    return `
        <div class="table-container">
            <table>
                <thead>
                    <tr>
                        ${columnas.map(c =>
                            `<th>${escapar(etiqueta(c))}</th>`
                        ).join("")}

                        ${acciones ? "<th>Acciones</th>" : ""}
                    </tr>
                </thead>

                <tbody>
                    ${datos.map((fila, indice) => `
                        <tr>
                            ${columnas.map(c => `
                                <td>
                                    ${c.startsWith("estado") || c === "semaforo"
                                        ? estadoBadge(fila[c])
                                        : escapar(mostrarValor(fila[c], c))}
                                </td>
                            `).join("")}

                            ${acciones
                                ? `<td>${acciones(fila, indice)}</td>`
                                : ""}
                        </tr>
                    `).join("")}
                </tbody>
            </table>
        </div>
    `;
}

/* CARGAR MODULOS */

async function cargarModulo(nombre) {
    const modulo = modulos[nombre];
    const pagina = $(nombre);

    pagina.innerHTML = "<p>Cargando informacion...</p>";

    try {
        const datos = await solicitar(modulo.ruta);

        const rutas = especificacion?.paths || {};

        const crear = rutas[modulo.ruta]?.post;

        const rutaIndividual = Object.keys(rutas).find(
            ruta => ruta.startsWith(modulo.ruta + "/{")
                && ruta.endsWith("}")
                && ruta.split("/").length === 3
        );

        const editar = rutas[rutaIndividual]?.put;
        const eliminar = rutas[rutaIndividual]?.delete;

        pagina.innerHTML = `
            <article class="panel">

                <div class="panel-header">
                    <div>
                        <h2>${escapar(modulo.titulo)}</h2>
                        <p>${datos.length} registros encontrados</p>
                    </div>

                    ${crear
                        ? `<button class="btn-primary" id="nuevo-registro">
                            + Nuevo registro
                           </button>`
                        : ""}
                </div>

                ${construirTabla(
                    datos,
                    editar || eliminar
                        ? (fila, indice) => `
                            <div class="actions">

                                ${editar
                                    ? `<button class="btn-warning btn-small"
                                        data-editar="${indice}">Editar</button>`
                                    : ""}

                                ${eliminar
                                    ? `<button class="btn-danger btn-small"
                                        data-eliminar="${indice}">Eliminar</button>`
                                    : ""}

                            </div>
                        `
                        : null
                )}

            </article>
        `;

        $("nuevo-registro")?.addEventListener("click", () => {
            abrirFormulario(nombre, crear, "POST");
        });

        pagina.querySelectorAll("[data-editar]").forEach(boton => {
            boton.addEventListener("click", () => {
                abrirFormulario(
                    nombre,
                    editar,
                    "PUT",
                    datos[Number(boton.dataset.editar)]
                );
            });
        });

        pagina.querySelectorAll("[data-eliminar]").forEach(boton => {
            boton.addEventListener("click", async () => {
                const fila = datos[Number(boton.dataset.eliminar)];
                const id = fila[modulo.id];

                if (!confirm("¿Deseas eliminar el registro #" + id + "?")) {
                    return;
                }

                try {
                    await solicitar(
                        modulo.ruta + "/" + encodeURIComponent(id),
                        { method: "DELETE" }
                    );

                    notificar("Registro eliminado correctamente");

                    await cargarModulo(nombre);

                } catch (error) {
                    notificar(error.message, "error");
                }
            });
        });

    } catch (error) {
        pagina.textContent = error.message;
        notificar(error.message, "error");
    }
}

/* FORMULARIOS BASADOS EN LA API */

function resolverEsquema(esquema) {
    if (esquema?.$ref) {
        const nombre = esquema.$ref.split("/").pop();

        return especificacion.components.schemas[nombre];
    }

    return esquema || {};
}

function tipoCampo(esquema) {
    const alternativa = esquema.anyOf?.find(
        opcion => opcion.type !== "null"
    );

    return resolverEsquema(alternativa || esquema);
}

function abrirFormulario(nombre, operacion, metodo, fila = {}) {
    const modulo = modulos[nombre];

    const esquema = resolverEsquema(
        operacion.requestBody?.content?.["application/json"]?.schema
    );

    const propiedades = esquema.properties || {};
    const requeridos = esquema.required || [];

    if (!Object.keys(propiedades).length) {
        notificar("Formulario no disponible para esta operacion", "error");
        return;
    }

    $("modal-title").textContent =
        (metodo === "POST" ? "Nuevo registro - " : "Editar - ")
        + modulo.titulo;

    $("modal-content").innerHTML = `
        <form id="form-registro">

            ${Object.entries(propiedades).map(([campo, original]) => {
                const info = tipoCampo(original);
                const obligatorio = requeridos.includes(campo);
                const valor = fila[campo] ?? "";
                const requerido = obligatorio ? "required" : "";

                let entrada;

                if (info.enum) {
                    entrada = `
                        <select name="${escapar(campo)}" ${requerido}>
                            <option value="">Seleccionar</option>

                            ${info.enum.map(opcion => `
                                <option value="${escapar(opcion)}"
                                    ${String(valor) === String(opcion)
                                        ? "selected" : ""}>
                                    ${escapar(opcion)}
                                </option>
                            `).join("")}
                        </select>
                    `;
                } else {
                    const tipo =
                        info.format === "date-time" ? "datetime-local" :
                        info.type === "integer" ||
                        info.type === "number" ? "number" : "text";

                    const valorCampo = tipo === "datetime-local"
                        ? String(valor).slice(0, 19)
                        : valor;

                    entrada = `
                        <input
                            name="${escapar(campo)}"
                            type="${tipo}"
                            value="${escapar(valorCampo)}"
                            ${tipo === "number" ? 'step="any"' : ""}
                            ${requerido}>
                    `;
                }

                return `
                    <div class="form-group">
                        <label>${escapar(etiqueta(campo))}</label>
                        ${entrada}
                    </div>
                `;
            }).join("")}

            <div class="form-actions">
                <button class="btn-secondary" type="button"
                    id="cancelar-formulario">
                    Cancelar
                </button>

                <button class="btn-primary" type="submit">
                    Guardar
                </button>
            </div>
        </form>
    `;

    $("modal").showModal();

    $("cancelar-formulario").onclick = () => $("modal").close();

    $("form-registro").onsubmit = async evento => {
        evento.preventDefault();

        const formulario = evento.currentTarget;
        const boton = formulario.querySelector('[type="submit"]');

        const datos = new FormData(formulario);
        const cuerpo = {};

        for (const [campo, valor] of datos.entries()) {
            const info = tipoCampo(propiedades[campo]);

            if (valor === "" && !requeridos.includes(campo)) {
                continue;
            }

            cuerpo[campo] =
                info.type === "integer" || info.type === "number"
                    ? Number(valor)
                    : valor;
        }

        const ruta = metodo === "PUT"
            ? modulo.ruta + "/" + encodeURIComponent(fila[modulo.id])
            : modulo.ruta;

        boton.disabled = true;

        try {
            await solicitar(ruta, {
                method: metodo,
                body: JSON.stringify(cuerpo)
            });

            $("modal").close();

            notificar("Registro guardado correctamente");

            await cargarModulo(nombre);

        } catch (error) {
            notificar(error.message, "error");

        } finally {
            boton.disabled = false;
        }
    };
}

/* MODULO DE CODIGOS QR */

async function cargarQR() {
    const pagina = $("qr");

    try {
        const entregas = await solicitar("/entregas");

        const disponibles = entregas.filter(
            entrega => entrega.estado_entrega === "En reparto"
        );

        pagina.innerHTML = `
            <article class="panel">

                <div class="panel-header">
                    <div>
                        <h2>Generador de codigos QR</h2>
                        <p>Confirmacion digital de entregas</p>
                    </div>
                </div>

                <form id="form-qr">

                    <div class="form-group">
                        <label>Seleccionar entrega</label>

                        <select id="entrega-qr" required>

                            <option value="">Seleccionar</option>

                            ${disponibles.map(e => `
                                <option value="${escapar(e.id_entrega)}">
                                    Entrega #${escapar(e.id_entrega)}
                                    - Pedido #${escapar(e.id_pedido)}
                                </option>
                            `).join("")}

                        </select>
                    </div>

                    <button class="btn-primary" type="submit">
                        Generar codigo QR
                    </button>
                </form>

                <div id="resultado-qr" class="qr-container"></div>

            </article>
        `;

        $("form-qr").onsubmit = async evento => {
            evento.preventDefault();

            const id = $("entrega-qr").value;
            const boton = evento.currentTarget.querySelector("button");

            boton.disabled = true;

            try {
                const respuesta = await fetch(
                    API + "/qr/generar/" + encodeURIComponent(id),
                    { method: "POST" }
                );

                if (!respuesta.ok) {
                    const error = await respuesta.json();

                    throw new Error(
                        error.detail || "No se pudo generar el QR"
                    );
                }

                if (qrUrl) URL.revokeObjectURL(qrUrl);

                qrUrl = URL.createObjectURL(await respuesta.blob());

                $("resultado-qr").innerHTML = `
                    <h2>Codigo QR generado</h2>

                    <p>Entrega #${escapar(id)}</p>

                    <img src="${qrUrl}" alt="Codigo QR de entrega">

                    <p>Validez: 24 horas | Uso unico</p>

                    <br>

                    <a href="${qrUrl}"
                       download="EntregaSmart_QR_${escapar(id)}.png"
                       class="btn-primary">
                        Descargar QR
                    </a>
                `;

                notificar("Codigo QR generado correctamente");

            } catch (error) {
                notificar(error.message, "error");

            } finally {
                boton.disabled = false;
            }
        };

    } catch (error) {
        pagina.textContent = error.message;
        notificar(error.message, "error");
    }
}

/* REPORTES */

async function cargarReportes() {
    const pagina = $("reportes");

    try {
        const [semaforo, perdidas, pedidos] = await Promise.all([
            solicitar("/reportes/semaforo"),
            solicitar("/reportes/perdidas"),
            solicitar("/reportes/pedidos")
        ]);

        pagina.innerHTML = `
            <article class="panel">
                <div class="panel-header">
                    <h2>Semaforo inteligente de entregas</h2>
                </div>

                ${construirTabla(semaforo)}
            </article>

            <article class="panel">
                <div class="panel-header">
                    <h2>Reporte de perdidas economicas</h2>
                </div>

                ${construirTabla(perdidas)}
            </article>

            <article class="panel">
                <div class="panel-header">
                    <h2>Resumen general de pedidos</h2>
                </div>

                ${construirTabla(pedidos)}
            </article>
        `;

    } catch (error) {
        pagina.textContent = error.message;
        notificar(error.message, "error");
    }
}

/* NAVEGACION ENTRE PAGINAS */

async function navegar(nombre) {
    document.querySelectorAll(".page").forEach(pagina => {
        pagina.classList.remove("active");
    });

    document.querySelectorAll(".nav-link").forEach(boton => {
        boton.classList.toggle(
            "active",
            boton.dataset.page === nombre
        );
    });

    $(nombre).classList.add("active");

    const titulos = {
        inicio: "Panel de control",
        qr: "Codigos QR",
        reportes: "Reportes inteligentes"
    };

    $("page-title").textContent =
        titulos[nombre] || modulos[nombre].titulo;

    $("page-subtitle").textContent =
        "Sistema inteligente de pedidos y entregas";

    if (nombre === "inicio") {
        await cargarInicio();

    } else if (nombre === "qr") {
        await cargarQR();

    } else if (nombre === "reportes") {
        await cargarReportes();

    } else {
        await cargarModulo(nombre);
    }
}

/* INICIALIZACION DEL SISTEMA */

document.addEventListener("DOMContentLoaded", async () => {
    document.querySelectorAll(".nav-link").forEach(boton => {
        boton.onclick = () => navegar(boton.dataset.page);
    });

    $("cerrar-modal").onclick = () => $("modal").close();

    $("btn-actualizar").onclick = cargarInicio;

    try {
        especificacion = await solicitar("/openapi.json");
    } catch (error) {
        notificar("No se pudieron cargar los formularios", "error");
    }

    await cargarInicio();
});
