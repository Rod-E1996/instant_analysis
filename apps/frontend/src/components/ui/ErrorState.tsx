interface ErrorStateProps {
  message: string;
}

export function ErrorState({ message }: ErrorStateProps) {
  return (
    <section className="status-panel status-panel-error">
      <h2>Algo salio mal en el analisis</h2>
      <p>{message}</p>
    </section>
  );
}