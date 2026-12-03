// Modal de confirmação: um só para o site todo.
// O botão clicado diz qual mensagem mostrar e qual formulário enviar.
const modal = document.getElementById("modal-confirmar");

modal.addEventListener("show.bs.modal", (evento) => {
    const botao = evento.relatedTarget;
    // textContent trata a mensagem como texto puro, nunca como HTML.
    document.getElementById("modal-mensagem").textContent = botao.dataset.mensagem;
    document.getElementById("modal-confirmado").setAttribute("form", botao.dataset.formulario);
});
