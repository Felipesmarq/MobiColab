// Toasts (Sonner) do MobiColab: mensagens do Django e o evento "toast" do
// cabeçalho HX-Trigger das respostas HTMX (docs/design.md §7). Depende de
// basecoat.min.js (registro de componentes) e toast.min.js (o toaster).
(() => {
  function mostrarToast(detalhe) {
    var toaster = document.getElementById("toaster");
    if (toaster && typeof toaster.toast === "function" && detalhe) {
      toaster.toast({
        category: detalhe.categoria || detalhe.category || "info",
        title: detalhe.titulo || detalhe.title,
        description: detalhe.descricao || detalhe.description,
      });
    }
  }

  document.addEventListener("DOMContentLoaded", function () {
    var dados = document.getElementById("mensagens-django");
    if (!dados) return;
    try {
      JSON.parse(dados.textContent).forEach(mostrarToast);
    } catch (erro) {
      // Mensagens malformadas não travam a página.
    }
  });

  document.addEventListener("toast", function (evento) {
    mostrarToast(evento.detail);
  });
})();
