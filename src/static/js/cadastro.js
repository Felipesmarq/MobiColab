// RF01, RNF03 — tela Criar conta: avisa quando a rede falha e troca o botão
// por "Tentar de novo" (o formulário vai por HTMX, como em envio-relato.js).
(function () {
  "use strict";

  function formularioDo(evento) {
    var alvo = evento.detail && evento.detail.elt;
    return alvo && alvo.closest ? alvo.closest("#formulario-cadastro") : null;
  }

  function avisoRede(formulario) {
    return formulario && formulario.querySelector("#erro-rede");
  }

  ["htmx:sendError", "htmx:timeout"].forEach(function (nome) {
    document.body.addEventListener(nome, function (evento) {
      var formulario = formularioDo(evento);
      var aviso = avisoRede(formulario);
      if (aviso) aviso.hidden = false;
      var rotulo = formulario && formulario.querySelector("[data-rotulo-padrao]");
      if (rotulo) rotulo.textContent = "Tentar de novo";
    });
  });

  document.body.addEventListener("htmx:beforeRequest", function (evento) {
    var aviso = avisoRede(formularioDo(evento));
    if (aviso) aviso.hidden = true;
  });

  // Conta criada não devolve o formulário: a resposta é o Início, com o
  // toast "Conta criada". Em vez de trocar o formulário por ela, abre a
  // página inteira.
  document.body.addEventListener("htmx:beforeSwap", function (evento) {
    var formulario = formularioDo(evento);
    if (!formulario || evento.detail.isError) return;
    var resposta = evento.detail.serverResponse || "";
    if (resposta.indexOf('id="formulario-cadastro"') === -1) {
      evento.detail.shouldSwap = false;
      window.location.assign(evento.detail.xhr.responseURL || window.location.href);
    }
  });
})();
