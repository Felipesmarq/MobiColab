// RF01, RNF03 — tela Entrar: mostra/oculta a senha e avisa quando a rede falha.
//
// O formulário vai por HTMX (como em envio-relato.js). Sem resposta do
// servidor, os campos continuam preenchidos e só o aviso aparece.
(function () {
  "use strict";

  function formularioDo(evento) {
    var alvo = evento.detail && evento.detail.elt;
    return alvo && alvo.closest ? alvo.closest("#formulario-entrar") : null;
  }

  function avisoRede(formulario) {
    return formulario && formulario.querySelector("#erro-rede");
  }

  ["htmx:sendError", "htmx:timeout"].forEach(function (nome) {
    document.body.addEventListener(nome, function (evento) {
      var aviso = avisoRede(formularioDo(evento));
      if (aviso) aviso.hidden = false;
    });
  });

  document.body.addEventListener("htmx:beforeRequest", function (evento) {
    var aviso = avisoRede(formularioDo(evento));
    if (aviso) aviso.hidden = true;
  });

  // Login bem-sucedido não devolve o formulário: a resposta é outra página.
  // Em vez de trocar o formulário por ela, abre a página inteira.
  document.body.addEventListener("htmx:beforeSwap", function (evento) {
    var formulario = formularioDo(evento);
    if (!formulario || evento.detail.isError) return;
    var resposta = evento.detail.serverResponse || "";
    if (resposta.indexOf('id="formulario-entrar"') === -1) {
      evento.detail.shouldSwap = false;
      window.location.assign(evento.detail.xhr.responseURL || window.location.href);
    }
  });

  document.addEventListener("click", function (evento) {
    var botao = evento.target.closest("[data-alternar-senha]");
    if (!botao) return;
    var campo = document.getElementById(botao.getAttribute("aria-controls"));
    if (!campo) return;
    var mostrando = campo.type === "text";
    campo.type = mostrando ? "password" : "text";
    botao.setAttribute("aria-pressed", String(!mostrando));
    botao.textContent = mostrando ? "Mostrar" : "Ocultar";
  });
})();
