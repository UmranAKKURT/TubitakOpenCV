const twilio = require('twilio');
require('dotenv').config();
const accountSid = process.env.TWILIO_ACCOUNT_SID
const authToken = process.env.TWILIO_AUTH_TOKEN
const client = new twilio(accountSid , authToken);
const fromNumber = process.env.TWILIO_PHONE_NUMBER

// SMS gönderme fonksiyonu
exports.sendSms = (phoneNumber, trainingName) => { 
    client.messages
        .create({
            body: `Merhaba! ${trainingName} adlı eğitime başarıyla kaydoldunuz.`,
            from: fromNumber,
            to: phoneNumber,
        })
        .then((message) => {
            console.log(`SMS başarıyla gönderildi. Mesaj ID: ${message.sid}`);
        })
        .catch((error) => {
            console.error('SMS gönderim hatası:', error);
        });
};