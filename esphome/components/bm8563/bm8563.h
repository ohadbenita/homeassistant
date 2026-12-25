#pragma once

#include "esphome/core/component.h"
#include "esphome/components/i2c/i2c.h"
#include "esphome/components/time/real_time_clock.h"

namespace esphome {
namespace bm8563 {

typedef struct
{
  int8_t hours;
  int8_t minutes;
  int8_t seconds;
} BM8563_TimeTypeDef;

typedef struct
{
  int8_t day;
  int8_t weekDay;
  int8_t month;
  int16_t year;
} BM8563_DateTypeDef;

class BM8563 : /*public Component,*/ public time::RealTimeClock, public i2c::I2CDevice {
  public:
    void setup() override;
    void update() override;
    // void loop() override;
    void dump_config() override;

    void set_sleep_duration(uint32_t time_ms);
    void read_time();
    void write_time();

    bool getVoltLow();


    void getTime(BM8563_TimeTypeDef* BM8563_TimeStruct);
    void getDate(BM8563_DateTypeDef* BM8563_DateStruct);

    void setTime(BM8563_TimeTypeDef* BM8563_TimeStruct);
    void setDate(BM8563_DateTypeDef* BM8563_DateStruct);

    int SetAlarmIRQ(int afterSeconds);
    int SetAlarmIRQ(const BM8563_TimeTypeDef &BM8563_TimeStruct);
    int SetAlarmIRQ(const BM8563_DateTypeDef &BM8563_DateStruct, const BM8563_TimeTypeDef &BM8563_TimeStruct);
    int SetAlarmIRQ(const std::string &isoTimestamp);

    void clearIRQ();
    void disableIRQ();

    void WriteReg(uint8_t reg, uint8_t data);
    uint8_t ReadReg(uint8_t reg);
    void parseIsoTimestamp(const std::string &timestamp, BM8563_DateTypeDef *date, BM8563_TimeTypeDef *time);

  private:


      uint8_t bcd2ToByte(uint8_t value);
      uint8_t byteToBcd2(uint8_t value);

      uint8_t trdata[7];
      optional<uint64_t> sleep_duration_;
      bool setupComplete;
};

}  // namespace bm8563
}  // namespace esphome
