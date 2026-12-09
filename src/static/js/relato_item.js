// RF05 — confirmar/contestar em linha: aviso no card + toast quando a rede
// falha. Os botões continuam no DOM (nada foi trocado) para tentar de novo.
(function () {
  "use strict";

  function formularioDeVoto(evento) {
    var alvo = evento.detail && evento.detail.elt;
    return alvo && alvo.closest ? alvo.closest("[data-formulario-voto]") : null;
  }

  function avisoDoCartao(formulario) {
    var cartao = formulario && formulario.closest("[data-cartao-relato]");
    return cartao && cartao.querySelector("[data-erro-voto]");
  }

  ["htmx:sendError", "htmx:timeout"].forEach(function (nome) {
    document.body.addEventListener(nome, function (evento) {
      var formulario = formularioDeVoto(evento);
      if (!formulario) return;
      var aviso = avisoDoCartao(formulario);
      if (aviso) aviso.hidden = false;
      document.dispatchEvent(
        new CustomEvent("toast", {
          detail: {
            category: "destructive",
            title: "Sem conexão",
            description: "Seu voto não foi enviado. Tente de novo.",
          },
        })
      );
    });
  });

  document.body.addEventListener("htmx:beforeRequest", function (evento) {
    var aviso = avisoDoCartao(formularioDeVoto(evento));
    if (aviso) aviso.hidden = true;
  });
})();
