export function LoadingState() {
  return (
    <section className="status-panel status-panel-loading">
      <div className="loader-orbit" />
      <div>
        <h2>La IA esta analizando tus datos...</h2>
        <p>
          Se esta cargando el archivo, perfilando el dataset y generando
          sugerencias de visualizacion.
        </p>
      </div>
    </section>
  );
}