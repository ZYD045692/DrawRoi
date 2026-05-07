package com.utils;

public class NameUtil {

    private static final String[] COMPOUND_SURNAMES = {
        "欧阳", "太史", "端木", "上官", "司马", "东方", "独孤", "南宫",
        "夏侯", "诸葛", "尉迟", "皇甫", "公孙", "慕容", "司徒", "司空",
        "令狐", "轩辕", "宇文", "长孙"
    };

    public static String[] parseName(String fullName) {
        if (fullName == null || fullName.isEmpty()) {
            return new String[]{"", ""};
        }

        String firstName = fullName.substring(0, 1);
        String lastName = fullName.substring(1);

        if (fullName.length() >= 2) {
            String possibleCompound = fullName.substring(0, 2);
            for (String compound : COMPOUND_SURNAMES) {
                if (compound.equals(possibleCompound)) {
                    firstName = compound;
                    lastName = fullName.substring(2);
                    break;
                }
            }
        }
        return new String[]{firstName, lastName};
    }
}
