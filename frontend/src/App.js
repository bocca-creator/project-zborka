import React from "react";
import "./App.css";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import CS2ServerBuilder from "./components/CS2ServerBuilder";

function App() {
  return (
    <div className="App">
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<CS2ServerBuilder />} />
        </Routes>
      </BrowserRouter>
    </div>
  );
}

export default App;
