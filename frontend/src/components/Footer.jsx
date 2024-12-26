import React from "react";
import "../css/Footer.css"; // CSS dosyasını bağlayın

const Footer = () => {
  return (
    <footer className="footer">
      <div className="footer-container">
        <div className="footer-column">
          <h4 className="footer-header">Çalışma Saatleri</h4>
          <p className="footer-text">SALI 09:00 - 18:00 <br />Çarşamba 09:00 - 18:00 <br />Perşembe 09:00 - 18:00 <br />CUMA 09:00 - 18:00 <br />CUMARTESİ 09:00 - 18:00 <br />PAZAR: 10:00 – 18:00</p>

        </div>
        <div className="footer-column">
          <h4 className="footer-header">İletişim</h4>
          <p className="footer-text">+90 (505) 795 78 45</p>
          <p className="footer-text">spakademi@gmail.com</p>
          <p className="footer-text">
            Gültepe, Park Apt, Mustafa Kemal Paşa Blv. Park Sitesi C Blok 22/A, 38050 Melikgazi/Kayseri
          </p>
        </div>
        <div className="footer-column">
          <h4 className="footer-header">SP Akademi</h4>
          <p className="footer-text">Bizimle iletişime geçmek için tıklayın:</p>
          <button style={{ padding: "10px 20px", width: "200px", marginRight: "185px", background: "white", color: "#fa8072", border: "none", borderRadius: "5px", cursor: "pointer" }}>
            İletişim Kur
          </button>
        </div>
      </div>
      <div className="footer-links">

        <a href="www.spakademi.com">Google</a>
        <a href="https://www.instagram.com/sp.guzellikakademisi/" target="_blank">Instagram</a>
      </div>
    </footer>
  );
};

export default Footer;
