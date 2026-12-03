// Formulário de projeto: busca nas listas de pessoas, participantes e
// cadastro rápido. Quem valida e grava é sempre o servidor (Python).

// Tom Select transforma um <select> comum em lista com busca.
function criarBusca(select, opcoes = {}) {
    return new TomSelect(select, { maxOptions: null, sortField: [{ field: "text" }], ...opcoes });
}

const coordenador = criarBusca("#coordenador");

// ---------- Participantes (só existem no cadastro) ----------
// Escolher uma pessoa cria uma linha na tabela; a linha é que vai no formulário.
function montarParticipantes(secao) {
    const linhas = secao.querySelector("tbody");
    const modelo = secao.querySelector("template");

    const busca = criarBusca(secao.querySelector(".escolher-pessoa"), {
        onItemAdd(valor) {
            const texto = this.options[valor].text;
            // Espera o Tom Select terminar a escolha antes de mexer na lista.
            setTimeout(() => {
                adicionarLinha(valor, texto);
                this.clear(true);
                this.removeOption(valor, true);
            });
        },
    });

    function adicionarLinha(valor, texto) {
        const linha = modelo.content.cloneNode(true).querySelector("tr");
        linha.querySelector("input").value = valor;
        linha.querySelector(".nome-pessoa").textContent = texto;
        linhas.append(linha);
    }

    // Quem já está na tabela (página voltou com erro) sai da lista de busca.
    linhas.querySelectorAll("input").forEach((campo) => busca.removeOption(campo.value, true));

    linhas.addEventListener("click", (evento) => {
        if (!evento.target.closest(".remover-pessoa")) return;
        const linha = evento.target.closest("tr");
        busca.addOption({
            value: linha.querySelector("input").value,
            text: linha.querySelector(".nome-pessoa").textContent.trim(),
        });
        linha.remove();
    });

    return busca;
}

const listas = { coordenador };
document.querySelectorAll(".participantes").forEach((secao) => {
    listas[secao.dataset.campo] = montarParticipantes(secao);
});

// ---------- Cadastro rápido (modais) ----------
// Envia o formulário do modal sem sair da página.
document.querySelectorAll(".cadastro-rapido").forEach((modal) => {
    const formulario = modal.querySelector("form");
    const avisos = modal.querySelector(".avisos");
    const salvar = modal.querySelector("[type=submit]");
    let destino = null; // qual lista abriu o modal

    modal.addEventListener("show.bs.modal", (evento) => {
        destino = evento.relatedTarget.dataset.destino;
        formulario.reset();
        avisos.replaceChildren();
    });

    function mostrarErros(mensagens) {
        avisos.replaceChildren(...mensagens.map((mensagem) => {
            const aviso = document.createElement("div");
            aviso.className = "alert alert-danger py-2";
            aviso.textContent = mensagem;
            return aviso;
        }));
    }

    formulario.addEventListener("submit", async (evento) => {
        evento.preventDefault(); // não recarrega a página
        salvar.disabled = true;
        try {
            const resposta = await fetch(formulario.action, {
                method: "POST",
                body: new FormData(formulario),
            });
            if (resposta.redirected) {
                mostrarErros(["Sua sessão terminou. Entre de novo em outra aba e clique em Salvar."]);
                return;
            }
            const dados = await resposta.json();
            if (!resposta.ok) {
                mostrarErros(dados.erros);
                return;
            }
            // A pessoa nova entra em todas as listas do seu tipo.
            modal.dataset.listas.split(" ").forEach((nome) => {
                listas[nome].addOption({ value: dados.valor, text: dados.texto });
            });
            if (destino === "coordenador") coordenador.setValue(dados.valor);
            bootstrap.Modal.getInstance(modal).hide();
        } catch {
            mostrarErros(["Não foi possível salvar. Tente de novo."]);
        } finally {
            salvar.disabled = false;
        }
    });
});
