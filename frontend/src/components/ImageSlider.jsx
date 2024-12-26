import React from "react";
import { Swiper, SwiperSlide } from "swiper/react";
import { EffectCoverflow, Pagination } from "swiper/modules";
import "swiper/css";
import "swiper/css/effect-coverflow";
import "swiper/css/pagination";
import "../css/SliderImage.css";

// Resim dosyalarını import ettik.
import image1 from "../images/imageslider/image1.jpeg";
import image2 from "../images/imageslider/image2.jpeg";
import image3 from "../images/imageslider/image3.jpeg";
import image4 from "../images/imageslider/image4.jpeg";
import image5 from "../images/imageslider/image5.jpeg";
import image6 from "../images/imageslider/image6.jpeg";

const images = [
  { src: image1, alt: "Slide 1" },
  { src: image2, alt: "Slide 2" },
  { src: image3, alt: "Slide 3" },
  { src: image4, alt: "Slide 4" },
  { src: image5, alt: "Slide 5" },
  { src: image6, alt: "Slide 6" },
];

export default function ImageSlider() {
  return (
    <Swiper
      effect={"coverflow"}
      grabCursor={true}
      centeredSlides={true}
      slidesPerView={"auto"}
      coverflowEffect={{
        rotate: 50,
        stretch: 0,
        depth: 100,
        modifier: 1,
        slideShadows: true,
      }}
      pagination={{ clickable: true }}
      modules={[EffectCoverflow, Pagination]}
      className="custom-coverflow-swiper"
    >
      {images.map((image, index) => (
        <SwiperSlide key={index} className="custom-coverflow-slide">
          <img src={image.src} alt={image.alt} />
        </SwiperSlide>
      ))}
    </Swiper>
  );
}
