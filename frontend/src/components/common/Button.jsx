export default function Button({ children, variant = "primary", ...props }) {
  return (
    <button className={`button ${variant}`} type="button" {...props}>
      {children}
    </button>
  );
}
