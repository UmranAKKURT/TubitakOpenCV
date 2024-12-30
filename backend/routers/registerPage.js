const express = require("express");
const router = express.Router();
const { join } = require("path");
const User = require(join(__dirname, "..", "model", "userModel.js"));
const { sendSms } = require("../services/smsService");

// Telefon numarasını +90 formatına çeviren yardımcı fonksiyondur.
const formatPhoneNumber = (phone) => {
  if (phone.startsWith("0")) {
    return "+90" + phone.slice(1); // 0 ile başlıyorsa +90 ekle
  } else if (/^5\d{9}$/.test(phone)) {
    return "+90" + phone; // 5 ile başlıyor ama +90 veya 0 yoksa başına ekle
  }
  return phone; // Zaten +90 ile başlıyorsa olduğu gibi döner
};

router.post("/", async (req, res) => {
  try {
    const { name, phone, education, birthDate } = req.body;
    if (
      !name ||
      !phone ||
      !Array.isArray(education) ||
      education.length === 0 ||
      !birthDate
    ) {
      return res.json({
        case: false,
        message: "Lütfen Tüm Alanları Doldurun!",
      });
    }

    // Telefon numarası kontrolü
    const phoneRGX = new RegExp(/^(?:\+90|0)?5\d{9}$/, "g"); // 0, +90 veya direkt 5 ile başlayanları kabul eder
    if (!phoneRGX.test(phone)) {
      return res.json({
        case: false,
        message: "Lütfen Geçerli Bir Telefon Numarası Girin!",
      });
    }

    // Telefon numarasını +90 formatına çeviriyoruz
    const formattedPhone = formatPhoneNumber(phone);

    // 18 yaş kontrolü
    const userBirthDate = new Date(birthDate);
    const today = new Date();
    const age = today.getFullYear() - userBirthDate.getFullYear();
    const monthDiff = today.getMonth() - userBirthDate.getMonth();
    const dayDiff = today.getDate() - userBirthDate.getDate();

    if (
      age < 18 ||
      (age === 18 && (monthDiff < 0 || (monthDiff === 0 && dayDiff < 0)))
    ) {
      return res.json({
        case: false,
        message: "Eğitime Kayıt Olmak İçin 18 Yaşından Büyük Olmalısınız!",
      });
    }

    const userControl = await User.find({
      name: name,
      phone: formattedPhone, // Kontrolde formatlanmış numarayı kullanıyoruz
      education: education,
      birthDate: birthDate,
    }).exec();

    if (userControl.length != 0) {
      return res.json({
        case: false,
        message: "Aynı Eğitime Birden Fazla Kez Kaydolamazsınız!",
      });
    }

    const user = new User({
      name: name,
      phone: formattedPhone, // Veritabanına +90 formatında kaydediyoruz
      education: education,
      birthDate: userBirthDate,
    });
    user
      .save()
      .then((data) => {
        let ID = data._id;
        ID = String(ID);
        req.session.userID = ID;

        // SMS gönderme fonksiyonu burada çağrılıyor
        const educationList = education.join(", "); // Eğitim listesini string'e çeviriyoruz.
        sendSms(formattedPhone, educationList); // Formatlanmış numara kullanılıyor
        return res.json({
          case: true,
          message: "Kullanıcı Kaydı Başarılı Bir Şekilde Yapıldı...",
        });
      })
      .catch((err) => {
        console.log(err);
        return res.json({
          case: false,
          message: "Bir Hata Oluştu!",
        });
      });
  } catch (error) {
    console.log(error);
    return res.json({
      case: false,
      message: "Beklenilmeyen Bir Hata Oluştu!",
    });
  }
});

module.exports = router;