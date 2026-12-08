import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import Header from "./Header.jsx";
import Simulator from "./Simulator.jsx";
import "./styles.css";

createRoot(document.getElementById("root")).render(
  <StrictMode>
    <Header />
    <Simulator />
  </StrictMode>,
);
