import React from 'react'
import "../css/HomePage.css"
import Slideshow from '../components/Slideshow'
import Slider from '../components/Slider'
import { Link } from 'react-router'
import MapEmbed from '../components/mapEmbed'
import ImageSlider from '../components/ImageSlider'
import Footer from '../components/footer'


const HomePage = () => {
  return (
    <div>
      <div>
        <Slideshow />
      </div>
      <section className='gif-container'>
        <img className='gif' src="/src/images/giff.gif" alt="" />
      </section>
      <div>
        <Slider />
      </div>
      <div className='sertifika-container'>
        <h1 className='sertifika-b'>M.E.B Onaylı <br />Egitimlerimiz</h1>
        <p className='sertifika-p'>
          Öğrencilerimize dünya yeniliklerine uygun, <br />
          sektörlerin tüm istek ve ihtiyaçlarını karşılayabilmelerini sağlayacak, <br />
          teori ve uygulamaları eksiksiz şekilde öğrenecekleri, <br />
          Milli Eğitim Bakanlığı Sertifikalı Eğitim Programları sunmaktayız. <br />
        </p>
        <Link to="/eğitimler">
          <button className='sertifika-button' >EĞİTİMLERİMİZİ İNCELE</button>
        </Link>
      </div>
      <div><ImageSlider /></div>


      <div>
        <MapEmbed></MapEmbed>
      </div>

      <Footer />




    </div>
  )
}

export default HomePage
